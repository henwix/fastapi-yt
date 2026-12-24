import hashlib
import secrets
from base64 import urlsafe_b64encode
from dataclasses import dataclass
from typing import cast

from app.application.oauth.dto import OAuthProviderUserData
from app.application.oauth.interfaces import IOAuthProvider, IOAuthProviderFactory, IOAuthService, IOAuthServiceFactory
from app.domain.common.repos.kv import IKVRepo
from app.domain.oauth.enums import OAuthProviderEnum
from app.domain.oauth.exceptions import OAuthInvalidStateError


@dataclass
class OAuthService(IOAuthService):
    _oauth_provider: IOAuthProvider
    _kv_repo: IKVRepo

    def _build_state_key(self, state: str) -> str:
        return f'oauth:state:{self._oauth_provider.provider_name}:{state}'

    def _build_pkce_key(self, state: str) -> str:
        return f'oauth:pkce_verifier:{self._oauth_provider.provider_name}:{state}'

    async def create_state(self) -> str:
        state = secrets.token_hex(16)
        key = self._build_state_key(state=state)
        await self._kv_repo.set(key=key, value=state, ttl_seconds=60 * 10)
        return state

    async def validate_state(self, state: str) -> None:
        key = self._build_state_key(state=state)
        cached_state = await self._kv_repo.getdel(key)
        if cached_state is None:
            raise OAuthInvalidStateError(
                provider=self._oauth_provider.provider_name,
                state=state,
                error_detail='state_not_found',
            )

    async def create_pkce(self, state: str) -> str:
        code_verifier = secrets.token_urlsafe(32)
        key = self._build_pkce_key(state=state)
        await self._kv_repo.set(key=key, value=code_verifier, ttl_seconds=60 * 10)
        verifier_hash = hashlib.sha256(code_verifier.encode('ascii')).digest()
        return urlsafe_b64encode(verifier_hash).rstrip(b'=').decode('ascii')

    async def get_pkce_verifier(self, state: str) -> str:
        key = self._build_pkce_key(state=state)
        verifier = cast(str | None, await self._kv_repo.getdel(key=key))
        if verifier is None:
            raise OAuthInvalidStateError(
                provider=self._oauth_provider.provider_name,
                state=state,
                error_detail='pkce_verifier_not_found',
            )
        return verifier

    async def get_login_url(self) -> str:
        state = await self.create_state()
        code_challenge = await self.create_pkce(state=state)
        return self._oauth_provider.get_login_url(state=state, code_challenge=code_challenge)

    async def exchange_code(self, code: str, state: str) -> str:
        code_verifier = await self.get_pkce_verifier(state=state)
        return await self._oauth_provider.exchange_code(code=code, code_verifier=code_verifier)

    async def get_user_data(self, token: str) -> OAuthProviderUserData:
        return await self._oauth_provider.get_user_data(token=token)


@dataclass
class OAuthServiceFactory(IOAuthServiceFactory):
    _kv_repo: IKVRepo
    _oauth_provider_factory: IOAuthProviderFactory

    def get(self, provider_name: OAuthProviderEnum) -> IOAuthService:
        provider = self._oauth_provider_factory.get(provider_name=provider_name)
        return OAuthService(_kv_repo=self._kv_repo, _oauth_provider=provider)

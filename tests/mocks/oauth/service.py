import secrets
from dataclasses import dataclass

from app.application.oauth.dto import OAuthProviderUserData
from app.application.oauth.interfaces import IOAuthProvider, IOAuthService, IOAuthServiceFactory
from app.domain.oauth.enums import OAuthProviderEnum
from tests.mocks.oauth import MockOAuthProvider


@dataclass
class MockOAuthService(IOAuthService):
    _oauth_provider: IOAuthProvider

    async def create_state(self) -> str:
        return secrets.token_hex(16)

    async def create_pkce(self, state: str) -> str:
        return secrets.token_hex(16)

    async def get_pkce_verifier(self, state: str) -> str:
        return secrets.token_hex(16)

    async def validate_state(self, state: str) -> None:
        return

    async def get_login_url(self) -> str:
        state = await self.create_state()
        code_challenge = await self.create_pkce(state=state)
        return self._oauth_provider.get_login_url(state=state, code_challenge=code_challenge)

    async def exchange_code(self, code: str, state: str) -> str:
        code_verifier = await self.get_pkce_verifier(state=state)
        return await self._oauth_provider.exchange_code(code=code, code_verifier=code_verifier)

    async def get_user_data(self, token: str) -> OAuthProviderUserData:
        return await self._oauth_provider.get_user_data(token=token)


class MockOAuthServiceFactory(IOAuthServiceFactory):
    provider = MockOAuthProvider()

    def get(self, provider_name: OAuthProviderEnum) -> IOAuthService:
        return MockOAuthService(_oauth_provider=self.provider)

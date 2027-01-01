import hashlib
import re
from base64 import urlsafe_b64encode

import pytest
from dishka import AsyncContainer

from app.application.oauth.interfaces import IOAuthServiceFactory
from app.domain.common.repos.kv import IKVRepo
from app.domain.oauth.enums import OAuthProviderEnum
from app.domain.oauth.exceptions import OAuthInvalidStateError


@pytest.mark.asyncio
@pytest.mark.parametrize('provider', [OAuthProviderEnum.GITHUB, OAuthProviderEnum.GOOGLE])
async def test_oauth_create_state_creates_correct_state_and_saves_it(
    container: AsyncContainer,
    provider: OAuthProviderEnum,
):
    async with container() as di:
        oauth_service_factory = await di.get(IOAuthServiceFactory)
        oauth_service = oauth_service_factory.get(provider)
        kv_repo = await di.get(IKVRepo)

        state = await oauth_service.create_state()

        assert re.fullmatch(r'[0-9a-f]{32}', state)

        saved_state = await kv_repo.get(key=f'oauth:state:{provider}:{state}')

        assert saved_state is not None


@pytest.mark.asyncio
@pytest.mark.parametrize('provider', [OAuthProviderEnum.GITHUB, OAuthProviderEnum.GOOGLE])
async def test_oauth_validate_state_raises_error_if_state_not_found(
    container: AsyncContainer,
    provider: OAuthProviderEnum,
):
    async with container() as di:
        oauth_service_factory = await di.get(IOAuthServiceFactory)
        oauth_service = oauth_service_factory.get(provider)

        state = 'invalid-state'

        with pytest.raises(OAuthInvalidStateError) as e:
            await oauth_service.validate_state(state=state)

        assert e.value.provider == provider
        assert e.value.state == state
        assert e.value.error_detail == 'state_not_found'


@pytest.mark.asyncio
@pytest.mark.parametrize('provider', [OAuthProviderEnum.GITHUB, OAuthProviderEnum.GOOGLE])
async def test_oauth_validate_state_validates_and_deletes_state(
    container: AsyncContainer,
    provider: OAuthProviderEnum,
):
    async with container() as di:
        oauth_service_factory = await di.get(IOAuthServiceFactory)
        oauth_service = oauth_service_factory.get(provider)
        kv_repo = await di.get(IKVRepo)

        state = await oauth_service.create_state()
        state_key = f'oauth:state:{provider}:{state}'

        saved_state = await kv_repo.get(key=state_key)
        assert saved_state is not None

        await oauth_service.validate_state(state=state)

        saved_state = await kv_repo.get(key=state_key)
        assert saved_state is None


@pytest.mark.asyncio
@pytest.mark.parametrize('provider', [OAuthProviderEnum.GITHUB, OAuthProviderEnum.GOOGLE])
async def test_oauth_create_pkce_creates_correct_challenge_and_saves_verifier(
    container: AsyncContainer,
    provider: OAuthProviderEnum,
):
    async with container() as di:
        oauth_service_factory = await di.get(IOAuthServiceFactory)
        oauth_service = oauth_service_factory.get(provider)
        kv_repo = await di.get(IKVRepo)

        state = 'test-state'

        code_challenge = await oauth_service.create_pkce(state=state)

        saved_verifier = await kv_repo.get(key=f'oauth:pkce_verifier:{provider}:{state}')

        assert saved_verifier is not None
        assert re.fullmatch(r'[A-Za-z0-9_-]{43}', saved_verifier)

        expected_challenge = (
            urlsafe_b64encode(hashlib.sha256(saved_verifier.encode('ascii')).digest()).rstrip(b'=').decode('ascii')
        )

        assert code_challenge == expected_challenge
        assert re.fullmatch(r'[A-Za-z0-9_-]{43}', code_challenge)


@pytest.mark.asyncio
@pytest.mark.parametrize('provider', [OAuthProviderEnum.GITHUB, OAuthProviderEnum.GOOGLE])
async def test_oauth_get_pkce_verifier_returns_verifier_and_deletes_it(
    container: AsyncContainer,
    provider: OAuthProviderEnum,
):
    async with container() as di:
        oauth_service_factory = await di.get(IOAuthServiceFactory)
        oauth_service = oauth_service_factory.get(provider)
        kv_repo = await di.get(IKVRepo)

        state = 'test-state'
        pkce_key = f'oauth:pkce_verifier:{provider}:{state}'

        await oauth_service.create_pkce(state=state)

        expected_verifier = await kv_repo.get(key=pkce_key)
        assert expected_verifier is not None

        verifier = await oauth_service.get_pkce_verifier(state=state)

        assert verifier == expected_verifier

        saved_verifier = await kv_repo.get(key=pkce_key)
        assert saved_verifier is None


@pytest.mark.asyncio
@pytest.mark.parametrize('provider', [OAuthProviderEnum.GITHUB, OAuthProviderEnum.GOOGLE])
async def test_oauth_get_pkce_verifier_raises_error_if_verifier_not_found(
    container: AsyncContainer,
    provider: OAuthProviderEnum,
):
    async with container() as di:
        oauth_service_factory = await di.get(IOAuthServiceFactory)
        oauth_service = oauth_service_factory.get(provider)

        state = 'test-state'

        with pytest.raises(OAuthInvalidStateError) as exc_info:
            await oauth_service.get_pkce_verifier(state=state)

        assert exc_info.value.provider == provider
        assert exc_info.value.state == state
        assert exc_info.value.error_detail == 'pkce_verifier_not_found'

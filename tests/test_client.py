import httpx
import pytest
import respx

from koreaaitel import KAT, AsyncKAT
from koreaaitel.resources.calls import Calls, AsyncCalls
from koreaaitel.resources.numbers import Numbers, AsyncNumbers
from koreaaitel._exceptions import KATError

BASE = "https://api.koreaaitel.com"


def _clear_env(monkeypatch):
    for prefix in ("KAT_", "KOREAAITEL_", "CLAWOPS_"):
        for name in ("API_KEY", "ACCOUNT_ID", "BASE_URL"):
            monkeypatch.delenv(prefix + name, raising=False)


class TestKATClient:
    def test_basic_init(self):
        client = KAT(api_key="sk_test", account_id="AC123")
        assert isinstance(client.calls, Calls)
        assert isinstance(client.numbers, Numbers)
        client.close()

    def test_env_var_init(self, monkeypatch):
        _clear_env(monkeypatch)
        monkeypatch.setenv("KAT_API_KEY", "sk_env")
        monkeypatch.setenv("KAT_ACCOUNT_ID", "AC_env")
        client = KAT()
        assert client._api_key == "sk_env"
        assert client._default_account_id == "AC_env"
        client.close()

    @pytest.mark.parametrize("prefix", ["KOREAAITEL_", "CLAWOPS_"])
    def test_legacy_env_var_fallback(self, monkeypatch, prefix):
        _clear_env(monkeypatch)
        monkeypatch.setenv(prefix + "API_KEY", "sk_old")
        monkeypatch.setenv(prefix + "ACCOUNT_ID", "AC_old")
        client = KAT()
        assert client._api_key == "sk_old"
        assert client._default_account_id == "AC_old"
        client.close()

    def test_kat_env_wins_over_legacy(self, monkeypatch):
        _clear_env(monkeypatch)
        monkeypatch.setenv("KAT_API_KEY", "sk_new")
        monkeypatch.setenv("KOREAAITEL_API_KEY", "sk_mid")
        monkeypatch.setenv("CLAWOPS_API_KEY", "sk_old")
        client = KAT(account_id="AC1")
        assert client._api_key == "sk_new"
        client.close()

    def test_missing_api_key(self, monkeypatch):
        _clear_env(monkeypatch)
        with pytest.raises(KATError, match="KAT_API_KEY"):
            KAT(account_id="AC123")

    def test_missing_account_id(self, monkeypatch):
        _clear_env(monkeypatch)
        with pytest.raises(KATError, match="KAT_ACCOUNT_ID"):
            KAT(api_key="sk_test")

    def test_accounts(self):
        client = KAT(api_key="sk_test", account_id="AC_main")
        other = client.accounts("AC_other")
        assert client.calls._account_id == "AC_main"
        assert other.calls._account_id == "AC_other"
        client.close()

    def test_context_manager(self):
        with KAT(api_key="sk_test", account_id="AC123") as client:
            assert isinstance(client.calls, Calls)

    @respx.mock
    def test_end_to_end(self):
        respx.post(f"{BASE}/v1/accounts/AC123/calls").mock(
            return_value=httpx.Response(201, json={
                "callId": "CA_test", "status": "queued", "to": "010", "from": "070",
                "direction": "outbound", "accountId": "AC123", "dateCreated": "2025-01-01T00:00:00Z",
            })
        )
        with KAT(api_key="sk_test", account_id="AC123", max_retries=0) as client:
            call = client.calls.create(to="010", from_="070", url="https://t.com")
            assert call.call_id == "CA_test"


class TestAsyncKAT:
    @pytest.mark.asyncio
    async def test_basic_init(self):
        client = AsyncKAT(api_key="sk_test", account_id="AC123")
        assert isinstance(client.calls, AsyncCalls)
        assert isinstance(client.numbers, AsyncNumbers)
        await client.close()

    @pytest.mark.asyncio
    async def test_context_manager(self):
        async with AsyncKAT(api_key="sk_test", account_id="AC123") as client:
            assert isinstance(client.calls, AsyncCalls)

    @pytest.mark.asyncio
    async def test_accounts(self):
        async with AsyncKAT(api_key="sk_test", account_id="AC_main") as client:
            other = client.accounts("AC_other")
            assert other.calls._account_id == "AC_other"

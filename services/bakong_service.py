
import os
import httpx


class BakongService:

    def __init__(self):
        self.base_url = os.getenv("BAKONG_BASE_URL")
        self.token = os.getenv("BAKONG_ACCESS_TOKEN")

        if not self.base_url:
            raise ValueError("BAKONG_BASE_URL is missing")

        if not self.token:
            raise ValueError("BAKONG_ACCESS_TOKEN is missing")

    # Common POST method
    async def post(
        self,
        endpoint: str,
        payload: dict | list,
        authenticated: bool = True
    ):
        headers = {
            "Content-Type": "application/json"
        }

        if authenticated:
            headers["Authorization"] = f"Bearer {self.token}"

        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                f"{self.base_url.rstrip('/')}{endpoint}",
                json=payload,
                headers=headers
            )

            response.raise_for_status()

            return response.json()

    # 1. Renew Token
    async def renew_token(self, email: str):
        return await self.post(
            "/v1/renew_token",
            {"email": email},
            authenticated=False
        )

    # 2. Generate Deeplink
    async def generate_deeplink(
        self,
        qr: str,
        source_info: dict | None = None
    ):
        payload = {"qr": qr}

        if source_info:
            payload["sourceInfo"] = source_info

        return await self.post(
            "/v1/generate_deeplink_by_qr",
            payload,
            authenticated=False
        )

    # 3. Check Transaction by MD5
    async def check_transaction_by_md5(self, md5: str):
        return await self.post(
            "/v1/check_transaction_by_md5",
            {"md5": md5}
        )

    # 4. Check Transaction by Full Hash
    async def check_transaction_by_hash(self, transaction_hash: str):
        return await self.post(
            "/v1/check_transaction_by_hash",
            {"hash": transaction_hash}
        )

    # 5. Check Transaction by Short Hash
    async def check_transaction_by_short_hash(
        self,
        transaction_hash: str,
        amount: float,
        currency: str
    ):
        return await self.post(
            "/v1/check_transaction_by_short_hash",
            {
                "hash": transaction_hash,
                "amount": amount,
                "currency": currency
            }
        )

    # 6. Check Bakong Account
    async def check_account(self, account_id: str):
        return await self.post(
            "/v1/check_bakong_account",
            {"accountId": account_id}
        )

    # 7. Check Transaction by Instruction Reference
    async def check_transaction_by_instruction_ref(
        self,
        instruction_ref: str
    ):
        return await self.post(
            "/v1/check_transaction_by_instruction_ref",
            {"instructionRef": instruction_ref}
        )

    # 8. Check Transaction by External Reference
    async def check_transaction_by_external_ref(
        self,
        external_ref: str
    ):
        return await self.post(
            "/v1/check_transaction_by_external_ref",
            {"externalRef": external_ref}
        )

    # 9. Check Transactions by MD5 List
    async def check_transaction_by_md5_list(
        self,
        md5_list: list[str]
    ):
        if not 1 <= len(md5_list) <= 50:
            raise ValueError("MD5 list must contain between 1 and 50 items")

        return await self.post(
            "/v1/check_transaction_by_md5_list",
            md5_list
        )

    # 10. Check Transactions by Full Hash List
    async def check_transaction_by_hash_list(
        self,
        hash_list: list[str]
    ):
        if not 1 <= len(hash_list) <= 50:
            raise ValueError("Hash list must contain between 1 and 50 items")

        return await self.post(
            "/v1/check_transaction_by_hash_list",
            hash_list
        )

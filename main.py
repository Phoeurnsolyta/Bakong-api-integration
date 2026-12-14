
from typing import Literal

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel, Field
from fastapi import UploadFile, File

from utils.hash_utils import generate_md5
from services.qr_service import decode_qr
from services.bakong_service import BakongService


# Load environment variables
load_dotenv()


# FastAPI application
app = FastAPI(
    title="Bakong Payment Integration",
    description="Bakong Open API Integration using FastAPI",
    version="1.0.0"
)


# Initialize Bakong service
bakong = BakongService()


# =====================================================
# REQUEST MODELS
# =====================================================

# 1. Renew Token
class RenewTokenRequest(BaseModel):
    email: str = Field(min_length=1)


# 2. Check Bakong Account
class AccountRequest(BaseModel):
    account_id: str = Field(alias="accountId", min_length=1)


# 3. Generate Deeplink
class SourceInfo(BaseModel):
    app_icon_url: str = Field(alias="appIconUrl")
    app_name: str = Field(alias="appName")
    app_deep_link_callback: str = Field(
        alias="appDeepLinkCallback"
    )


class DeeplinkRequest(BaseModel):
    qr: str = Field(min_length=1)
    source_info: SourceInfo | None = Field(
        default=None,
        alias="sourceInfo"
    )


# 4. Check Transaction by MD5
class Md5Request(BaseModel):
    md5: str = Field(min_length=32, max_length=32)


# 5. Check Transaction by Full Hash
class FullHashRequest(BaseModel):
    hash: str = Field(min_length=64, max_length=64)


# 6. Check Transaction by Short Hash
class ShortHashRequest(BaseModel):
    hash: str = Field(min_length=8, max_length=8)
    amount: float = Field(gt=0)
    currency: Literal["USD", "KHR"]


# 7. Check Transaction by Instruction Reference
class InstructionReferenceRequest(BaseModel):
    instruction_ref: str = Field(
        alias="instructionRef",
        min_length=1,
        max_length=35
    )


# 8. Check Transaction by External Reference
class ExternalReferenceRequest(BaseModel):
    external_ref: str = Field(
        alias="externalRef",
        min_length=1,
        max_length=35
    )

class GenerateMd5Request(BaseModel):
    qr: str = Field(min_length=1)
    
# =====================================================
# COMMON ERROR HANDLER
# =====================================================

async def execute_api(operation):
    try:
        return await operation

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code,
            detail={
                "message": "Bakong API returned an HTTP error",
                "bakong_response": e.response.text[:1000]
            }
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Cannot connect to Bakong API"
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


# =====================================================
# 1. RENEW TOKEN
# =====================================================

@app.post("/bakong/renew-token", tags=["Token"])
async def renew_token(request: RenewTokenRequest):

    return await execute_api(
        bakong.renew_token(request.email)
    )


# =====================================================
# 2. GENERATE DEEPLINK
# =====================================================

@app.post("/bakong/generate-deeplink", tags=["Payment"])
async def generate_deeplink(request: DeeplinkRequest):

    source_info = (
        request.source_info.model_dump(by_alias=True)
        if request.source_info else None
    )

    return await execute_api(
        bakong.generate_deeplink(
            request.qr,
            source_info
        )
    )


# =====================================================
# 3. CHECK TRANSACTION BY MD5
# =====================================================

@app.post("/bakong/check-transaction-by-md5", tags=["Transaction"])
async def check_transaction_by_md5(request: Md5Request):

    return await execute_api(
        bakong.check_transaction_by_md5(request.md5)
    )


# =====================================================
# 4. CHECK TRANSACTION BY FULL HASH
# =====================================================

@app.post("/bakong/check-transaction-by-hash", tags=["Transaction"])
async def check_transaction_by_hash(request: FullHashRequest):

    return await execute_api(
        bakong.check_transaction_by_hash(request.hash)
    )


# =====================================================
# 5. CHECK TRANSACTION BY SHORT HASH
# =====================================================

@app.post("/bakong/check-transaction", tags=["Transaction"])
async def check_transaction(request: ShortHashRequest):

    return await execute_api(
        bakong.check_transaction_by_short_hash(
            request.hash,
            request.amount,
            request.currency
        )
    )


# =====================================================
# 6. CHECK BAKONG ACCOUNT
# =====================================================

@app.post("/bakong/check-account", tags=["Account"])
async def check_account(request: AccountRequest):

    return await execute_api(
        bakong.check_account(request.account_id)
    )


# =====================================================
# 7. CHECK TRANSACTION BY INSTRUCTION REFERENCE
# =====================================================

@app.post(
    "/bakong/check-transaction-by-instruction-ref",
    tags=["Transaction"]
)
async def check_transaction_by_instruction_ref(
    request: InstructionReferenceRequest
):

    return await execute_api(
        bakong.check_transaction_by_instruction_ref(
            request.instruction_ref
        )
    )


# =====================================================
# 8. CHECK TRANSACTION BY EXTERNAL REFERENCE
# =====================================================

@app.post(
    "/bakong/check-transaction-by-external-ref",
    tags=["Transaction"]
)
async def check_transaction_by_external_ref(
    request: ExternalReferenceRequest
):

    return await execute_api(
        bakong.check_transaction_by_external_ref(
            request.external_ref
        )
    )


# =====================================================
# 9. CHECK TRANSACTIONS BY MD5 LIST
# =====================================================

@app.post(
    "/bakong/check-transactions-by-md5-list",
    tags=["Transaction"]
)
async def check_transactions_by_md5_list(
    md5_list: list[str] = Body(
        ...,
        min_length=1,
        max_length=50
    )
):

    return await execute_api(
        bakong.check_transaction_by_md5_list(md5_list)
    )


# =====================================================
# 10. CHECK TRANSACTIONS BY FULL HASH LIST
# =====================================================

@app.post(
    "/bakong/check-transactions-by-hash-list",
    tags=["Transaction"]
)
async def check_transactions_by_hash_list(
    hash_list: list[str] = Body(
        ...,
        min_length=1,
        max_length=50
    )
):

    return await execute_api(
        bakong.check_transaction_by_hash_list(hash_list)
    )

@app.post("/bakong/decode-qr", tags=["QR"])
async def decode_qr_image(
    file: UploadFile = File(...)
):

    image_bytes = await file.read()

    try:
        qr_string = decode_qr(image_bytes)

        return {
            "success": True,
            "qr": qr_string
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
        
@app.post("/bakong/generate-md5", tags=["QR"])
async def generate_md5_endpoint(request: GenerateMd5Request):

    md5_hash = generate_md5(request.qr)

    return {
        "success": True,
        "qr": request.qr,
        "md5": md5_hash
    }

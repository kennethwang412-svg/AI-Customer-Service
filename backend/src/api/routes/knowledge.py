from fastapi import Body, Depends

from pycore.api import APIRouter, success_response
from pycore.api.routes import handle_errors
from src.api.deps import get_current_user, get_knowledge_service
from src.models.auth import UserProfileSchema
from src.models.knowledge import KnowledgeUploadRequest
from src.services.knowledge_service import KnowledgeService

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


@router.get("/documents")
@handle_errors
async def list_documents(
    current_user: UserProfileSchema = Depends(get_current_user),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
):
    data = await knowledge_service.list_documents()
    return success_response(
        data=data.model_dump(),
        message="获取知识文档列表成功",
        current_user=current_user.id,
    )


@router.get("/documents/{document_id}")
@handle_errors
async def get_document_detail(
    document_id: str,
    current_user: UserProfileSchema = Depends(get_current_user),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
):
    data = await knowledge_service.get_document_detail(document_id)
    return success_response(
        data=data.model_dump(),
        message="获取知识文档详情成功",
        current_user=current_user.id,
    )


@router.post("/upload")
@handle_errors
async def upload_document(
    payload: KnowledgeUploadRequest = Body(...),
    current_user: UserProfileSchema = Depends(get_current_user),
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
):
    data = await knowledge_service.upload_document(payload)
    return success_response(
        data=data.model_dump(),
        message="知识文档上传成功",
        current_user=current_user.id,
    )

"""FastAPI backend service for AI Content Agent."""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import uuid
import os

from agent.brain import run_agent
from agent.executor import execute_plan
from agent.planner import create_plan
from config import (
    IMAGE_DIR,
    LOG_FILE,
    OUTPUT_DIR,
    VIDEO_DIR,
    UPLOAD_DIR,
    ensure_project_dirs,
)
from models.model_service import model_service
from models.config_db import config_db
from tools.ai_writer import generate_script
from tools.video_tool import generate_video, generate_video_with_images
from tools.image_tool import generate_cover_image


class ContentGenerationRequest(BaseModel):
    goal: str = "生成适合短视频平台的内容"
    count: int = 5


class ModelGenerationRequest(BaseModel):
    prompt: str


class ECommerceVideoRequest(BaseModel):
    """带货视频生成请求 - 支持三种方式"""
    mode: str  # "text_only", "image_script", "image_material"
    goal: str = ""
    script: str = ""
    count: int = 1
    uploaded_images: list[str] = []  # 上传的图片URL列表
    materials: list[str] = []  # 素材列表（文案+图片）


class SaveProviderUpdate(BaseModel):
    api_key: str = ""
    base_url: str = ""


class SaveModelRequest(BaseModel):
    provider_id: int
    model_name: str
    model_type: str = "text"


class TestConnectionRequest(BaseModel):
    api_key: str
    base_url: str
    provider_name: str


class SetDefaultModelRequest(BaseModel):
    model_id: int


app = FastAPI(title="AI Content Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def setup_logging() -> None:
    """Configure logging for the API."""
    ensure_project_dirs()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


setup_logging()


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "AI Content Agent API",
        "version": "1.0.0",
        "endpoints": {
            "generate": "POST /api/generate",
            "results": "GET /api/results",
            "image": "GET /api/images/{filename}",
            "video": "GET /api/videos/{filename}",
            "providers": "GET /api/providers",
            "models": "GET /api/models",
        },
    }


@app.post("/api/generate")
async def generate_content(request: ContentGenerationRequest):
    """Generate AI content based on goal and count."""
    if request.count <= 0 or request.count > 50:
        raise HTTPException(status_code=400, detail="Count must be between 1 and 50")

    try:
        results = run_agent(goal=request.goal, count=request.count)
        output_file = OUTPUT_DIR / "data.json"
        output_file.write_text(
            json.dumps(results, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return {"success": True, "results": results, "count": len(results)}
    except Exception as e:
        logging.error(f"Generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/results")
async def get_results():
    """Get previously generated results from data.json."""
    data_file = OUTPUT_DIR / "data.json"
    if not data_file.exists():
        return {"success": True, "results": []}
    try:
        results = json.loads(data_file.read_text(encoding="utf-8"))
        return {"success": True, "results": results}
    except Exception as e:
        logging.error(f"Failed to read results: {str(e)}")
        return {"success": True, "results": []}


@app.get("/api/images/{filename}")
async def get_image(filename: str):
    """Serve generated images."""
    image_path = IMAGE_DIR / filename
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(image_path, media_type="image/png")


@app.get("/api/videos/{filename}")
async def get_video(filename: str):
    """Serve generated videos."""
    video_path = VIDEO_DIR / filename
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    return FileResponse(video_path, media_type="video/mp4")


# ========== 模型供应商和模型管理 API ==========

@app.get("/api/providers")
async def get_providers():
    """获取所有供应商"""
    providers = model_service.get_all_providers()
    return {"success": True, "providers": providers}


@app.get("/api/providers/{provider_id}")
async def get_provider(provider_id: int):
    """获取单个供应商"""
    provider = model_service.get_provider_by_id(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return {"success": True, "provider": provider}


@app.put("/api/providers/{provider_id}/config")
async def update_provider_config(provider_id: int, request: SaveProviderUpdate):
    """更新供应商配置（API Key和Base URL）"""
    success = model_service.update_provider_config(provider_id, request.api_key, request.base_url)
    if not success:
        raise HTTPException(status_code=404, detail="Provider not found")
    return {"success": True}


@app.post("/api/models/fetch")
async def fetch_models(request: TestConnectionRequest):
    """从API获取模型列表"""
    models = model_service.fetch_remote_models(
        api_key=request.api_key,
        base_url=request.base_url,
        provider_name=request.provider_name
    )
    return {"success": True, "models": models}


@app.post("/api/models/test-connection")
async def test_connection(request: TestConnectionRequest):
    """测试API连接"""
    success = model_service.test_connection(
        api_key=request.api_key,
        base_url=request.base_url,
        provider_name=request.provider_name
    )
    return {"success": success, "connected": success}


@app.get("/api/models")
async def get_models(provider_id: int = None):
    """获取模型列表"""
    if provider_id:
        models = model_service.get_models_by_provider(provider_id)
    else:
        models = model_service.get_all_models()
    return {"success": True, "models": models}


@app.get("/api/models/default")
async def get_default_model(model_type: str = "text"):
    """获取默认模型"""
    model = model_service.get_default_model(model_type)
    return {"success": True, "model": model}


@app.post("/api/models")
async def add_model(request: SaveModelRequest):
    """添加模型"""
    model_id = model_service.add_model(
        provider_id=request.provider_id,
        model_name=request.model_name,
        model_type=request.model_type
    )
    if model_id == -1:
        raise HTTPException(status_code=404, detail="Provider not found")
    return {"success": True, "model_id": model_id}


@app.delete("/api/models/{model_id}")
async def delete_model(model_id: int):
    """删除模型"""
    success = model_service.delete_model(model_id)
    if not success:
        raise HTTPException(status_code=404, detail="Model not found")
    return {"success": True}


@app.post("/api/models/default")
async def set_default_model(request: SetDefaultModelRequest):
    """设置默认模型"""
    success = model_service.set_default_model(request.model_id)
    if not success:
        raise HTTPException(status_code=404, detail="Model not found")
    return {"success": True}


@app.post("/api/generate/text")
async def generate_text_endpoint(request: ModelGenerationRequest):
    """生成文本内容"""
    result = model_service.generate_text(request.prompt, model_type="text")
    return result


@app.post("/api/generate/image")
async def generate_image_endpoint(request: ModelGenerationRequest):
    """生成图片"""
    result = model_service.generate_image(request.prompt, model_type="image")
    return result


@app.post("/api/generate/video")
async def generate_video_endpoint(request: ModelGenerationRequest):
    """生成视频"""
    result = model_service.generate_video(request.prompt, model_type="video")
    return result


@app.post("/api/upload/image")
async def upload_image(file: UploadFile = File(...)):
    """上传图片文件"""
    ensure_project_dirs()
    
    # 生成唯一文件名
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "jpg"
    unique_filename = f"{uuid.uuid4()}.{file_ext}"
    file_path = UPLOAD_DIR / unique_filename
    
    # 保存文件
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # 返回可访问的URL
    file_url = f"/api/uploads/{unique_filename}"
    return {"success": True, "url": file_url, "filename": unique_filename}


@app.get("/api/uploads/{filename}")
async def get_uploaded_file(filename: str):
    """获取上传的文件"""
    file_path = UPLOAD_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)


@app.post("/api/ecommerce/generate")
async def generate_ecommerce_video(request: ECommerceVideoRequest):
    """生成带货视频 - 支持三种方式"""
    ensure_project_dirs()
    results = []
    
    try:
        for i in range(request.count):
            result = {
                "index": i,
                "mode": request.mode,
                "topic": "",
                "script": "",
                "image_url": "",
                "video_url": "",
                "status": "success"
            }
            
            ai_generated_image_paths = []
            uploaded_image_paths = []
            
            # 处理上传的图片
            if request.uploaded_images:
                for img_url in request.uploaded_images:
                    filename = img_url.split("/")[-1]
                    image_path = UPLOAD_DIR / filename
                    if image_path.exists():
                        uploaded_image_paths.append(str(image_path))
            
            if request.mode == "text_only":
                # 方式1: 纯内容目标需求文本
                topic = request.goal or "带货视频"
                result["topic"] = topic
                
                # 步骤1: 生成文案
                script = generate_script(topic)
                result["script"] = script
                
                # 步骤2: 处理图片
                # 如果有用户上传的图片，优先使用用户的；否则AI生成
                if uploaded_image_paths:
                    result["image_url"] = request.uploaded_images[0]
                else:
                    try:
                        image_result = model_service.generate_image(
                            prompt=f"为以下带货文案生成一张吸引人的图片：{script[:200]}",
                            model_type="image"
                        )
                        if image_result["success"] and image_result.get("image_path"):
                            ai_generated_image_paths.append(image_result["image_path"])
                            result["image_url"] = f"/api/images/{Path(image_result['image_path']).name}"
                    except Exception as e:
                        logger.warning(f"AI image generation failed: {e}, falling back to cover image")
                        # 如果AI生成失败，用简单的封面图
                        image_path = generate_cover_image(topic, i)
                        ai_generated_image_paths.append(str(image_path))
                        result["image_url"] = f"/api/images/{Path(image_path).name}"
                
                # 步骤3: 生成视频 - 优先用用户上传的图片，其次用AI生成的
                all_images = uploaded_image_paths + ai_generated_image_paths
                if all_images:
                    video_path = generate_video_with_images(topic, script, i, all_images, duration=45.0)
                else:
                    video_path = generate_video(topic, script, i, duration=45.0)
                result["video_url"] = f"/api/videos/{Path(video_path).name}"
                
            elif request.mode == "image_script":
                # 方式2: 文案脚本+上传图片
                topic = request.goal or "带货视频"
                result["topic"] = topic
                script = request.script if request.script else generate_script(topic)
                result["script"] = script
                
                # 如果有上传的图片，优先用上传的；没有的话，根据文案生成一张
                if uploaded_image_paths:
                    result["image_url"] = request.uploaded_images[0]
                else:
                    try:
                        image_result = model_service.generate_image(
                            prompt=f"为以下带货文案生成一张吸引人的图片：{script[:200]}",
                            model_type="image"
                        )
                        if image_result["success"] and image_result.get("image_path"):
                            result["image_url"] = f"/api/images/{Path(image_result['image_path']).name}"
                            ai_generated_image_paths.append(image_result["image_path"])
                    except Exception as e:
                        logger.warning(f"AI image generation failed: {e}")
                
                # 生成视频
                all_images = uploaded_image_paths + ai_generated_image_paths
                if all_images:
                    video_path = generate_video_with_images(topic, script, i, all_images, duration=45.0)
                else:
                    video_path = generate_video(topic, script, i, duration=45.0)
                
                result["video_url"] = f"/api/videos/{Path(video_path).name}"
                
            elif request.mode == "image_material":
                # 方式3: 上传图片+文案素材
                topic = request.goal or "带货视频"
                result["topic"] = topic
                
                # 合并素材生成文案
                material_text = "\n".join(request.materials)
                combined_prompt = f"{request.goal}\n\n素材：{material_text}"
                script = generate_script(combined_prompt)
                result["script"] = script
                
                # 如果有上传的图片，优先用上传的；没有的话，根据文案生成一张
                if uploaded_image_paths:
                    result["image_url"] = request.uploaded_images[0]
                else:
                    try:
                        image_result = model_service.generate_image(
                            prompt=f"为以下带货文案生成一张吸引人的图片：{script[:200]}",
                            model_type="image"
                        )
                        if image_result["success"] and image_result.get("image_path"):
                            result["image_url"] = f"/api/images/{Path(image_result['image_path']).name}"
                            ai_generated_image_paths.append(image_result["image_path"])
                    except Exception as e:
                        logger.warning(f"AI image generation failed: {e}")
                
                # 生成视频
                all_images = uploaded_image_paths + ai_generated_image_paths
                if all_images:
                    video_path = generate_video_with_images(topic, script, i, all_images, duration=45.0)
                else:
                    video_path = generate_video(topic, script, i, duration=45.0)
                
                result["video_url"] = f"/api/videos/{Path(video_path).name}"
            
            results.append(result)
        
        # 保存结果到data.json
        output_file = OUTPUT_DIR / "data.json"
        output_file.write_text(
            json.dumps(results, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        
        return {"success": True, "results": results}
        
    except Exception as e:
        logging.exception("Ecommerce video generation failed: %s", str(e))
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)

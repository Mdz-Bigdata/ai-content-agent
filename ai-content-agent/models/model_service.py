"""模型服务，支持多供应商模型管理和连接测试"""
from __future__ import annotations

import requests
from models.config_db import config_db
from typing import Any, Dict, List


class ModelService:
    """模型服务"""
    
    @staticmethod
    def get_all_providers() -> List[Dict[str, Any]]:
        """获取所有供应商"""
        return config_db.get_all_providers()
    
    @staticmethod
    def get_enabled_providers() -> List[Dict[str, Any]]:
        """获取启用的供应商"""
        return config_db.get_enabled_providers()
    
    @staticmethod
    def get_provider_by_id(provider_id: int) -> Dict[str, Any] | None:
        """根据ID获取供应商"""
        return config_db.get_provider_by_id(provider_id)
    
    @staticmethod
    def update_provider_api_key(provider_id: int, api_key: str) -> bool:
        """更新供应商API Key (保持向后兼容)"""
        return config_db.update_provider(provider_id, api_key=api_key)
    
    @staticmethod
    def update_provider_config(provider_id: int, api_key: str, base_url: str) -> bool:
        """更新供应商配置（API Key和Base URL）"""
        update_data = {}
        if api_key:
            update_data["api_key"] = api_key
        if base_url:
            update_data["base_url"] = base_url
        return config_db.update_provider(provider_id, **update_data)
    
    @staticmethod
    def get_models_by_provider(provider_id: int) -> List[Dict[str, Any]]:
        """获取供应商的所有模型"""
        return config_db.get_models_by_provider(provider_id)
    
    @staticmethod
    def get_all_models() -> List[Dict[str, Any]]:
        """获取所有模型"""
        return config_db.get_all_models()
    
    @staticmethod
    def get_default_model(model_type: str = "text") -> Dict[str, Any] | None:
        """获取默认模型"""
        return config_db.get_default_model(model_type)
    
    @staticmethod
    def fetch_remote_models(api_key: str, base_url: str, provider_name: str) -> List[Dict[str, Any]]:
        """从供应商API获取模型列表"""
        try:
            # 根据不同供应商使用不同的方式获取模型列表
            if provider_name.lower() == "gemini":
                return ModelService._fetch_gemini_models(api_key)
            elif provider_name.lower() == "anthropic":
                return ModelService._fetch_anthropic_models()
            else:
                # 默认使用OpenAI兼容格式
                return ModelService._fetch_openai_compatible_models(api_key, base_url, provider_name)
        except Exception as e:
            print(f"[{provider_name}] 获取远程模型失败: {e}")
            return []
    
    @staticmethod
    def _fetch_openai_compatible_models(api_key: str, base_url: str, provider_name: str) -> List[Dict[str, Any]]:
        """获取OpenAI兼容格式的模型列表"""
        try:
            url = f"{base_url.rstrip('/')}/models"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                models = []
                for m in data.get("data", []):
                    model_id = m.get("id", "")
                    if model_id:
                        models.append({
                            "id": model_id,
                            "model_name": model_id
                        })
                return models
            else:
                print(f"[{provider_name}] API 请求失败: {response.status_code}")
                return []
        except Exception as e:
            print(f"[{provider_name}] 请求异常: {e}")
            return []
    
    @staticmethod
    def _fetch_gemini_models(api_key: str) -> List[Dict[str, Any]]:
        """获取Gemini模型列表"""
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                models = []
                for m in data.get("models", []):
                    # 过滤出支持 generateContent 的模型
                    if "generateContent" in m.get("supportedGenerationMethods", []):
                        m_name = m.get("name", "").replace("models/", "")
                        models.append({
                            "id": m_name,
                            "model_name": m_name
                        })
                return models
            else:
                # 返回默认Gemini模型列表
                return [
                    {"id": "gemini-2.0-flash", "model_name": "gemini-2.0-flash"},
                    {"id": "gemini-2.0-flash-exp", "model_name": "gemini-2.0-flash-exp"},
                    {"id": "gemini-1.5-pro", "model_name": "gemini-1.5-pro"},
                    {"id": "gemini-1.5-flash", "model_name": "gemini-1.5-flash"}
                ]
        except Exception as e:
            print(f"[Gemini] 请求异常: {e}")
            return [
                {"id": "gemini-2.0-flash", "model_name": "gemini-2.0-flash"},
                {"id": "gemini-1.5-pro", "model_name": "gemini-1.5-pro"},
                {"id": "gemini-1.5-flash", "model_name": "gemini-1.5-flash"}
            ]
    
    @staticmethod
    def _fetch_anthropic_models() -> List[Dict[str, Any]]:
        """获取Anthropic模型列表（Claude没有API获取，返回常用列表）"""
        return [
            {"id": "claude-3-5-sonnet-20241022", "model_name": "claude-3-5-sonnet-20241022"},
            {"id": "claude-3-5-haiku-20241022", "model_name": "claude-3-5-haiku-20241022"},
            {"id": "claude-3-opus-20240229", "model_name": "claude-3-opus-20240229"},
            {"id": "claude-3-sonnet-20240229", "model_name": "claude-3-sonnet-20240229"},
            {"id": "claude-3-haiku-20240307", "model_name": "claude-3-haiku-20240307"}
        ]
    
    @staticmethod
    def test_connection(api_key: str, base_url: str, provider_name: str) -> bool:
        """测试API连接"""
        try:
            if provider_name.lower() == "gemini":
                return ModelService._test_gemini_connection(api_key)
            elif provider_name.lower() == "anthropic":
                return ModelService._test_anthropic_connection(api_key, base_url)
            else:
                return ModelService._test_openai_compatible_connection(api_key, base_url)
        except Exception as e:
            print(f"[{provider_name}] 连接测试失败: {e}")
            return False
    
    @staticmethod
    def _test_openai_compatible_connection(api_key: str, base_url: str) -> bool:
        """测试OpenAI兼容API连接"""
        try:
            url = f"{base_url.rstrip('/')}/models"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            response = requests.get(url, headers=headers, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"连接测试失败: {e}")
            return False
    
    @staticmethod
    def _test_gemini_connection(api_key: str) -> bool:
        """测试Gemini API连接"""
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
            response = requests.get(url, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"Gemini连接测试失败: {e}")
            return False
    
    @staticmethod
    def _test_anthropic_connection(api_key: str, base_url: str) -> bool:
        """测试Anthropic API连接"""
        try:
            url = f"{base_url.rstrip('/')}/messages"
            headers = {
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            }
            data = {
                "model": "claude-3-haiku-20240307",
                "max_tokens": 1,
                "messages": [{"role": "user", "content": "hi"}]
            }
            response = requests.post(url, headers=headers, json=data, timeout=10)
            return response.status_code in [200, 429]  # 429是速率限制，说明key有效
        except Exception as e:
            print(f"Anthropic连接测试失败: {e}")
            return False
    
    @staticmethod
    def add_model(provider_id: int, model_name: str, model_type: str = "text") -> int:
        """添加模型"""
        provider = config_db.get_provider_by_id(provider_id)
        if not provider:
            return -1
        
        # 检查是否已存在
        existing = config_db.get_model_by_provider_and_name(provider_id, model_name)
        if existing:
            return existing["id"]
        
        return config_db.add_model(
            provider_id=provider_id,
            provider_name=provider["name"],
            model_name=model_name,
            model_type=model_type,
            api_key=provider.get("api_key", ""),
            base_url=provider.get("base_url", "")
        )
    
    @staticmethod
    def delete_model(model_id: int) -> bool:
        """删除模型"""
        return config_db.delete_model(model_id)
    
    @staticmethod
    def set_default_model(model_id: int) -> bool:
        """设置默认模型"""
        return config_db.set_default_model(model_id)
    
    @staticmethod
    def generate_text(prompt: str, model_type: str = "text") -> Dict[str, Any]:
        """使用配置的默认模型生成文本
        
        Args:
            prompt: 提示词
            model_type: 模型类型（text/image/video）
            
        Returns:
            包含 success 和 content 的字典
        """
        try:
            # 获取默认模型
            model = config_db.get_default_model(model_type)
            if not model:
                return {"success": False, "content": None, "error": "没有配置默认模型"}
            
            provider = config_db.get_provider_by_id(model["provider_id"])
            if not provider:
                return {"success": False, "content": None, "error": "找不到供应商"}
            
            provider_name = provider.get("name", "")
            api_key = provider.get("api_key", "") or model.get("api_key", "")
            base_url = provider.get("base_url", "") or model.get("base_url", "")
            model_name = model.get("model_name", "")
            
            if not api_key:
                return {"success": False, "content": None, "error": "未配置API Key"}
            
            # 根据不同供应商调用不同API
            if provider_name.lower() in ["openai", "deepseek", "volcengine", "dashscope", "kling"]:
                return ModelService._generate_openai_compatible(
                    prompt=prompt,
                    api_key=api_key,
                    base_url=base_url,
                    model_name=model_name
                )
            elif provider_name.lower() == "anthropic":
                return ModelService._generate_anthropic(
                    prompt=prompt,
                    api_key=api_key,
                    base_url=base_url,
                    model_name=model_name
                )
            elif provider_name.lower() == "gemini":
                return ModelService._generate_gemini(
                    prompt=prompt,
                    api_key=api_key,
                    model_name=model_name
                )
            else:
                return {"success": False, "content": None, "error": f"不支持的供应商: {provider_name}"}
                
        except Exception as e:
            print(f"文本生成失败: {e}")
            return {"success": False, "content": None, "error": str(e)}
    
    @staticmethod
    def _generate_openai_compatible(prompt: str, api_key: str, base_url: str, model_name: str) -> Dict[str, Any]:
        """使用OpenAI兼容API生成文本"""
        try:
            url = f"{base_url.rstrip('/')}/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": model_name,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.8,
                "max_tokens": 1024
            }
            response = requests.post(url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                return {"success": True, "content": content}
            else:
                return {"success": False, "content": None, "error": f"API错误: {response.status_code}"}
        except Exception as e:
            return {"success": False, "content": None, "error": str(e)}
    
    @staticmethod
    def _generate_anthropic(prompt: str, api_key: str, base_url: str, model_name: str) -> Dict[str, Any]:
        """使用Anthropic API生成文本"""
        try:
            url = f"{base_url.rstrip('/')}/messages"
            headers = {
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            }
            data = {
                "model": model_name,
                "max_tokens": 1024,
                "messages": [{"role": "user", "content": prompt}]
            }
            response = requests.post(url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                content = result.get("content", [{}])[0].get("text", "")
                return {"success": True, "content": content}
            else:
                return {"success": False, "content": None, "error": f"API错误: {response.status_code}"}
        except Exception as e:
            return {"success": False, "content": None, "error": str(e)}
    
    @staticmethod
    def _generate_gemini(prompt: str, api_key: str, model_name: str) -> Dict[str, Any]:
        """使用Google Gemini API生成文本"""
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            headers = {
                "Content-Type": "application/json"
            }
            data = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.8,
                    "maxOutputTokens": 1024
                }
            }
            response = requests.post(url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                candidates = result.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        content = parts[0].get("text", "")
                        return {"success": True, "content": content}
                return {"success": False, "content": None, "error": "未返回内容"}
            else:
                return {"success": False, "content": None, "error": f"API错误: {response.status_code}"}
        except Exception as e:
            return {"success": False, "content": None, "error": str(e)}
    
    @staticmethod
    def generate_image(prompt: str, model_type: str = "image") -> Dict[str, Any]:
        """使用配置的默认模型生成图片
        
        Args:
            prompt: 提示词
            model_type: 模型类型（image）
            
        Returns:
            包含 success, content, image_path 的字典
        """
        try:
            model = config_db.get_default_model(model_type)
            if not model:
                return {"success": False, "content": None, "error": "没有配置图片模型"}
            
            provider = config_db.get_provider_by_id(model["provider_id"])
            if not provider:
                return {"success": False, "content": None, "error": "找不到供应商"}
            
            provider_name = provider.get("name", "")
            api_key = provider.get("api_key", "") or model.get("api_key", "")
            base_url = provider.get("base_url", "") or model.get("base_url", "")
            model_name = model.get("model_name", "")
            
            if not api_key:
                return {"success": False, "content": None, "error": "未配置API Key"}
            
            # 根据不同供应商调用不同API
            if provider_name.lower() in ["openai", "volcengine", "dashscope"]:
                return ModelService._generate_openai_image(
                    prompt=prompt,
                    api_key=api_key,
                    base_url=base_url,
                    model_name=model_name
                )
            elif provider_name.lower() == "gemini":
                return ModelService._generate_gemini_image(
                    prompt=prompt,
                    api_key=api_key,
                    model_name=model_name
                )
            else:
                return {"success": False, "content": None, "error": f"不支持的供应商: {provider_name}"}
                
        except Exception as e:
            print(f"图片生成失败: {e}")
            return {"success": False, "content": None, "error": str(e)}
    
    @staticmethod
    def _save_image_to_file(image_data: bytes) -> str:
        """将图片数据保存到本地文件"""
        from config import IMAGE_DIR, ensure_project_dirs
        import uuid
        ensure_project_dirs()
        
        filename = f"{uuid.uuid4()}.png"
        filepath = IMAGE_DIR / filename
        
        with open(filepath, "wb") as f:
            f.write(image_data)
        
        return str(filepath)
    
    @staticmethod
    def _generate_openai_image(prompt: str, api_key: str, base_url: str, model_name: str) -> Dict[str, Any]:
        """使用OpenAI兼容API生成图片"""
        try:
            url = f"{base_url.rstrip('/')}/images/generations"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": model_name,
                "prompt": prompt,
                "n": 1,
                "size": "1024x1024"
            }
            response = requests.post(url, headers=headers, json=data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                image_url = result.get("data", [{}])[0].get("url", "")
                
                if image_url:
                    # 下载图片并保存到本地
                    try:
                        img_response = requests.get(image_url, timeout=30)
                        if img_response.status_code == 200:
                            image_path = ModelService._save_image_to_file(img_response.content)
                            return {"success": True, "content": image_url, "image_path": image_path}
                    except Exception as download_error:
                        print(f"图片下载失败: {download_error}")
                        return {"success": True, "content": image_url, "image_path": None}
                
                return {"success": True, "content": image_url, "image_path": None}
            else:
                return {"success": False, "content": None, "error": f"API错误: {response.status_code}"}
        except Exception as e:
            return {"success": False, "content": None, "error": str(e)}
    
    @staticmethod
    def _generate_gemini_image(prompt: str, api_key: str, model_name: str) -> Dict[str, Any]:
        """使用Google Gemini API生成图片"""
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            headers = {
                "Content-Type": "application/json"
            }
            data = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.8
                }
            }
            response = requests.post(url, headers=headers, json=data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                candidates = result.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    for part in parts:
                        if "inline_data" in part:
                            import base64
                            image_data = base64.b64decode(part["inline_data"].get("data", ""))
                            image_path = ModelService._save_image_to_file(image_data)
                            return {"success": True, "content": part["inline_data"].get("data", ""), "image_path": image_path}
                return {"success": False, "content": None, "error": "未返回图片内容"}
            else:
                return {"success": False, "content": None, "error": f"API错误: {response.status_code}"}
        except Exception as e:
            return {"success": False, "content": None, "error": str(e)}
    
    @staticmethod
    def generate_video(prompt: str, model_type: str = "video") -> Dict[str, Any]:
        """使用配置的默认模型生成视频
        
        Args:
            prompt: 提示词
            model_type: 模型类型（video）
            
        Returns:
            包含 success 和 video_url 的字典
        """
        try:
            model = config_db.get_default_model(model_type)
            if not model:
                return {"success": False, "content": None, "error": "没有配置视频模型"}
            
            provider = config_db.get_provider_by_id(model["provider_id"])
            if not provider:
                return {"success": False, "content": None, "error": "找不到供应商"}
            
            provider_name = provider.get("name", "")
            api_key = provider.get("api_key", "") or model.get("api_key", "")
            base_url = provider.get("base_url", "") or model.get("base_url", "")
            model_name = model.get("model_name", "")
            
            if not api_key:
                return {"success": False, "content": None, "error": "未配置API Key"}
            
            # 根据不同供应商调用不同API
            if provider_name.lower() in ["openai", "volcengine", "dashscope", "kling"]:
                return ModelService._generate_openai_video(
                    prompt=prompt,
                    api_key=api_key,
                    base_url=base_url,
                    model_name=model_name
                )
            elif provider_name.lower() == "gemini":
                return ModelService._generate_gemini_video(
                    prompt=prompt,
                    api_key=api_key,
                    model_name=model_name
                )
            else:
                return {"success": False, "content": None, "error": f"不支持的供应商: {provider_name}"}
                
        except Exception as e:
            print(f"视频生成失败: {e}")
            return {"success": False, "content": None, "error": str(e)}
    
    @staticmethod
    def _generate_openai_video(prompt: str, api_key: str, base_url: str, model_name: str) -> Dict[str, Any]:
        """使用OpenAI兼容API生成视频"""
        try:
            url = f"{base_url.rstrip('/')}/videos/generations"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": model_name,
                "prompt": prompt
            }
            response = requests.post(url, headers=headers, json=data, timeout=120)
            
            if response.status_code == 200:
                result = response.json()
                video_url = result.get("data", [{}])[0].get("url", "")
                return {"success": True, "content": video_url}
            else:
                return {"success": False, "content": None, "error": f"API错误: {response.status_code}"}
        except Exception as e:
            return {"success": False, "content": None, "error": str(e)}
    
    @staticmethod
    def _generate_gemini_video(prompt: str, api_key: str, model_name: str) -> Dict[str, Any]:
        """使用Google Gemini API生成视频"""
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            headers = {
                "Content-Type": "application/json"
            }
            data = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": 0.8
                }
            }
            response = requests.post(url, headers=headers, json=data, timeout=120)
            
            if response.status_code == 200:
                result = response.json()
                candidates = result.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    for part in parts:
                        if "inline_data" in part:
                            return {"success": True, "content": part["inline_data"].get("data", "")}
                return {"success": False, "content": None, "error": "未返回视频内容"}
            else:
                return {"success": False, "content": None, "error": f"API错误: {response.status_code}"}
        except Exception as e:
            return {"success": False, "content": None, "error": str(e)}


# 全局实例
model_service = ModelService()

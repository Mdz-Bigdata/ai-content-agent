"""数据库模型和配置管理"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import BASE_DIR


DB_PATH = BASE_DIR / "data" / "config_db.json"


class ModelType(Enum):
    """模型类型"""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"


@dataclass
class ProviderInfo:
    """供应商信息"""
    id: int
    name: str
    display_name: str
    base_url: str
    model_types: List[str]
    api_key: str = ""
    enabled: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ModelConfig:
    """模型配置"""
    id: int
    provider_id: int
    provider_name: str
    model_name: str
    model_type: str
    api_key: str = ""
    base_url: str = ""
    is_default: bool = False
    enabled: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


# 内置供应商配置
BUILTIN_PROVIDERS = [
    {
        "id": 1,
        "name": "openai",
        "display_name": "OpenAI",
        "base_url": "https://api.openai.com/v1",
        "model_types": ["text", "image", "video"],
        "api_key": ""
    },
    {
        "id": 2,
        "name": "deepseek",
        "display_name": "DeepSeek",
        "base_url": "https://api.deepseek.com/v1",
        "model_types": ["text"],
        "api_key": ""
    },
    {
        "id": 3,
        "name": "anthropic",
        "display_name": "Anthropic (Claude)",
        "base_url": "https://api.anthropic.com/v1",
        "model_types": ["text"],
        "api_key": ""
    },
    {
        "id": 4,
        "name": "volcengine",
        "display_name": "火山引擎",
        "base_url": "https://ark.cn-beijing.volces.com/api/v3",
        "model_types": ["text", "image", "video"],
        "api_key": ""
    },
    {
        "id": 5,
        "name": "gemini",
        "display_name": "Google Gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta",
        "model_types": ["text", "image", "video"],
        "api_key": ""
    },
    {
        "id": 6,
        "name": "dashscope",
        "display_name": "阿里云百炼 (Qwen)",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "model_types": ["text", "image", "video"],
        "api_key": ""
    },
    {
        "id": 7,
        "name": "kling",
        "display_name": "Kling (可灵)",
        "base_url": "https://klingai.com/api/v1",
        "model_types": ["video"],
        "api_key": ""
    }
]


class ConfigDB:
    """配置数据库"""
    
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._data = self._load_db()
    
    def _load_db(self) -> Dict[str, Any]:
        """加载数据库"""
        if not self.db_path.exists():
            default_data = {
                "providers": BUILTIN_PROVIDERS,
                "models": [],
                "version": 1
            }
            self._save_db(default_data)
            return default_data
        
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            default_data = {
                "providers": BUILTIN_PROVIDERS,
                "models": [],
                "version": 1
            }
            self._save_db(default_data)
            return default_data
    
    def _save_db(self, data: Dict[str, Any]) -> None:
        """保存数据库"""
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    # ========== 供应商操作 ==========
    
    def get_all_providers(self) -> List[Dict[str, Any]]:
        """获取所有供应商"""
        return self._data.get("providers", [])
    
    def get_enabled_providers(self) -> List[Dict[str, Any]]:
        """获取启用的供应商"""
        return [p for p in self._data.get("providers", []) if p.get("enabled", True)]
    
    def get_provider_by_id(self, provider_id: int) -> Optional[Dict[str, Any]]:
        """根据ID获取供应商"""
        for p in self._data.get("providers", []):
            if p["id"] == provider_id:
                return p
        return None
    
    def get_provider_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """根据名称获取供应商"""
        for p in self._data.get("providers", []):
            if p["name"] == name.lower():
                return p
        return None
    
    def update_provider(self, provider_id: int, **kwargs) -> bool:
        """更新供应商"""
        for p in self._data.get("providers", []):
            if p["id"] == provider_id:
                p.update(kwargs)
                self._save_db(self._data)
                return True
        return False
    
    # ========== 模型操作 ==========
    
    def get_all_models(self) -> List[Dict[str, Any]]:
        """获取所有模型"""
        return self._data.get("models", [])
    
    def get_models_by_provider(self, provider_id: int) -> List[Dict[str, Any]]:
        """获取供应商的所有模型"""
        return [m for m in self._data.get("models", []) if m["provider_id"] == provider_id]
    
    def get_model_by_id(self, model_id: int) -> Optional[Dict[str, Any]]:
        """根据ID获取模型"""
        for m in self._data.get("models", []):
            if m["id"] == model_id:
                return m
        return None
    
    def get_model_by_provider_and_name(self, provider_id: int, model_name: str) -> Optional[Dict[str, Any]]:
        """根据供应商和模型名称获取"""
        for m in self._data.get("models", []):
            if m["provider_id"] == provider_id and m["model_name"] == model_name:
                return m
        return None
    
    def add_model(self, provider_id: int, provider_name: str, model_name: str, 
                  model_type: str, api_key: str = "", base_url: str = "") -> int:
        """添加模型"""
        models = self._data.get("models", [])
        new_id = max((m["id"] for m in models), default=0) + 1
        
        new_model = {
            "id": new_id,
            "provider_id": provider_id,
            "provider_name": provider_name,
            "model_name": model_name,
            "model_type": model_type,
            "api_key": api_key,
            "base_url": base_url,
            "is_default": False,
            "enabled": True,
            "created_at": datetime.now().isoformat()
        }
        
        models.append(new_model)
        self._data["models"] = models
        self._save_db(self._data)
        return new_id
    
    def update_model(self, model_id: int, **kwargs) -> bool:
        """更新模型"""
        for m in self._data.get("models", []):
            if m["id"] == model_id:
                m.update(kwargs)
                self._save_db(self._data)
                return True
        return False
    
    def delete_model(self, model_id: int) -> bool:
        """删除模型"""
        models = self._data.get("models", [])
        new_models = [m for m in models if m["id"] != model_id]
        if len(new_models) != len(models):
            self._data["models"] = new_models
            self._save_db(self._data)
            return True
        return False
    
    def set_default_model(self, model_id: int) -> bool:
        """设置默认模型"""
        for m in self._data.get("models", []):
            if m["id"] == model_id:
                m["is_default"] = True
            else:
                m["is_default"] = False
        self._save_db(self._data)
        return True
    
    def get_default_model(self, model_type: str = "text") -> Optional[Dict[str, Any]]:
        """获取默认模型"""
        for m in self._data.get("models", []):
            if m["is_default"] and m["enabled"] and m["model_type"] == model_type:
                return m
        # 如果没有默认模型，返回第一个启用的模型
        for m in self._data.get("models", []):
            if m["enabled"] and m["model_type"] == model_type:
                return m
        return None


# 全局实例
config_db = ConfigDB()

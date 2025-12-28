"""Configuration management for OpenProject MCP Server"""

import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv


@dataclass
class Config:
    """Configuration for OpenProject MCP Server"""
    
    base_url: str
    api_key: str
    proxy: Optional[str] = None
    verify_ssl: bool = True
    log_level: str = "INFO"
    test_connection_on_startup: bool = False
    
    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables"""
        load_dotenv()
        
        base_url = os.getenv("OPENPROJECT_URL")
        api_key = os.getenv("OPENPROJECT_API_KEY")
        
        if not base_url or not api_key:
            raise ValueError(
                "OPENPROJECT_URL and OPENPROJECT_API_KEY must be set in environment variables"
            )
        
        return cls(
            base_url=base_url,
            api_key=api_key,
            proxy=os.getenv("OPENPROJECT_PROXY"),
            verify_ssl=os.getenv("OPENPROJECT_VERIFY_SSL", "true").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            test_connection_on_startup=os.getenv("TEST_CONNECTION_ON_STARTUP", "false").lower() == "true",
        )

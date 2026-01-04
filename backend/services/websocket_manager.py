"""
WebSocket连接管理器
管理WebSocket连接、消息广播、断线重连
"""

from typing import Dict, Set
from fastapi import WebSocket
import asyncio
import json
from datetime import datetime


class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        # 活动连接
        self.active_connections: Dict[str, WebSocket] = {}
        # 连接创建时间
        self.connection_times: Dict[str, datetime] = {}
        # 心跳任务
        self.heartbeat_tasks: Dict[str, asyncio.Task] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """
        接受新的WebSocket连接
        
        Args:
            websocket: WebSocket连接对象
            client_id: 客户端唯一标识
        """
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.connection_times[client_id] = datetime.now()
        
        # 启动心跳检测
        self.heartbeat_tasks[client_id] = asyncio.create_task(
            self._heartbeat(client_id)
        )
        
        print(f"[WebSocket] 客户端 {client_id} 已连接")
    
    def disconnect(self, client_id: str):
        """
        断开WebSocket连接
        
        Args:
            client_id: 客户端唯一标识
        """
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        
        if client_id in self.connection_times:
            del self.connection_times[client_id]
        
        # 取消心跳任务
        if client_id in self.heartbeat_tasks:
            self.heartbeat_tasks[client_id].cancel()
            del self.heartbeat_tasks[client_id]
        
        print(f"[WebSocket] 客户端 {client_id} 已断开")
    
    async def send_personal_message(self, message: dict, client_id: str):
        """
        发送消息给特定客户端
        
        Args:
            message: 消息内容
            client_id: 客户端唯一标识
        """
        if client_id in self.active_connections:
            try:
                websocket = self.active_connections[client_id]
                await websocket.send_json(message)
            except Exception as e:
                print(f"[WebSocket] 发送消息失败: {e}")
                self.disconnect(client_id)
    
    async def broadcast(self, message: dict):
        """
        广播消息给所有连接的客户端
        
        Args:
            message: 消息内容
        """
        disconnected_clients = []
        
        for client_id, websocket in self.active_connections.items():
            try:
                await websocket.send_json(message)
            except Exception as e:
                print(f"[WebSocket] 广播失败给 {client_id}: {e}")
                disconnected_clients.append(client_id)
        
        # 清理断开的连接
        for client_id in disconnected_clients:
            self.disconnect(client_id)
    
    async def send_step(self, step_data: dict, client_id: str):
        """
        发送单步搜索信息
        
        Args:
            step_data: 步骤数据
            client_id: 客户端唯一标识
        """
        message = {
            "type": "step",
            "data": step_data,
            "timestamp": datetime.now().isoformat()
        }
        await self.send_personal_message(message, client_id)
    
    async def send_progress(self, progress: float, message: str, client_id: str):
        """
        发送进度信息
        
        Args:
            progress: 进度百分比 (0-100)
            message: 进度消息
            client_id: 客户端唯一标识
        """
        data = {
            "type": "progress",
            "progress": progress,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        await self.send_personal_message(data, client_id)
    
    async def send_complete(self, result: dict, client_id: str):
        """
        发送完成消息
        
        Args:
            result: 结果数据
            client_id: 客户端唯一标识
        """
        message = {
            "type": "complete",
            "data": result,
            "timestamp": datetime.now().isoformat()
        }
        await self.send_personal_message(message, client_id)
    
    async def send_error(self, error: str, client_id: str):
        """
        发送错误消息
        
        Args:
            error: 错误信息
            client_id: 客户端唯一标识
        """
        message = {
            "type": "error",
            "message": error,
            "timestamp": datetime.now().isoformat()
        }
        await self.send_personal_message(message, client_id)
    
    async def _heartbeat(self, client_id: str, interval: int = 30):
        """
        心跳检测
        
        Args:
            client_id: 客户端唯一标识
            interval: 心跳间隔（秒）
        """
        try:
            while client_id in self.active_connections:
                await asyncio.sleep(interval)
                
                # 发送心跳包
                ping_message = {
                    "type": "ping",
                    "timestamp": datetime.now().isoformat()
                }
                await self.send_personal_message(ping_message, client_id)
        
        except asyncio.CancelledError:
            # 任务被取消，正常退出
            pass
        except Exception as e:
            print(f"[WebSocket] 心跳异常 {client_id}: {e}")
            self.disconnect(client_id)
    
    def get_connection_count(self) -> int:
        """获取当前连接数"""
        return len(self.active_connections)
    
    def get_connection_info(self, client_id: str) -> dict:
        """
        获取连接信息
        
        Args:
            client_id: 客户端唯一标识
            
        Returns:
            连接信息字典
        """
        if client_id not in self.active_connections:
            return None
        
        connect_time = self.connection_times.get(client_id)
        duration = (datetime.now() - connect_time).total_seconds() if connect_time else 0
        
        return {
            "client_id": client_id,
            "connected_at": connect_time.isoformat() if connect_time else None,
            "duration_seconds": duration,
            "is_active": client_id in self.active_connections
        }


# 全局连接管理器实例
manager = ConnectionManager()

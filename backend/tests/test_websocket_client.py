"""
WebSocket客户端测试脚本
用于测试WebSocket实时推送功能
"""

import asyncio
import json
import websockets
from websockets.exceptions import ConnectionClosed


async def test_websocket():
    """测试WebSocket连接和实时推送"""
    
    uri = "ws://localhost:8000/api/ws/solve"
    
    # 测试迷宫配置
    test_request = {
        "action": "start",
        "data": {
            "maze": {
                "rows": 10,
                "cols": 10,
                "grid": [[0 for _ in range(10)] for _ in range(10)],
                "start": {"x": 0, "y": 0},
                "end": {"x": 9, "y": 9}
            },
            "algorithm": {
                "algorithm": "astar",
                "heuristic": "manhattan",
                "weight": 1.0,
                "allow_diagonal": False
            },
            "return_steps": True
        }
    }
    
    print(f"连接到 {uri}...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✓ WebSocket连接成功")
            
            # 发送求解请求
            print("\n发送求解请求...")
            await websocket.send(json.dumps(test_request))
            print("✓ 请求已发送")
            
            # 接收消息
            print("\n接收服务器消息：")
            print("-" * 60)
            
            step_count = 0
            progress_updates = 0
            
            while True:
                try:
                    message = await asyncio.wait_for(
                        websocket.recv(),
                        timeout=30.0
                    )
                    
                    data = json.loads(message)
                    msg_type = data.get("type")
                    
                    if msg_type == "connected":
                        print(f"[连接] {data.get('message')}")
                        print(f"[连接] 客户端ID: {data.get('client_id')}")
                    
                    elif msg_type == "step":
                        step_count += 1
                        if step_count % 10 == 0:  # 每10步打印一次
                            step_data = data.get("data", {})
                            print(f"[步骤] 第 {step_count} 步")
                    
                    elif msg_type == "progress":
                        progress_updates += 1
                        progress = data.get("progress", 0)
                        message_text = data.get("message", "")
                        print(f"[进度] {progress:.1f}% - {message_text}")
                    
                    elif msg_type == "complete":
                        result_data = data.get("data", {})
                        print("\n[完成] 求解完成！")
                        print(f"  - 成功: {result_data.get('success')}")
                        print(f"  - 路径长度: {result_data.get('path_length')}")
                        print(f"  - 扩展节点: {result_data.get('expanded_nodes')}")
                        print(f"  - 生成节点: {result_data.get('generated_nodes')}")
                        print(f"  - 执行时间: {result_data.get('execution_time'):.4f}秒")
                        print(f"  - 消息: {result_data.get('message')}")
                        break
                    
                    elif msg_type == "error":
                        print(f"\n[错误] {data.get('message')}")
                        break
                    
                    elif msg_type == "ping":
                        # 响应心跳
                        await websocket.send(json.dumps({"action": "pong"}))
                    
                    else:
                        print(f"[未知] 类型: {msg_type}")
                
                except asyncio.TimeoutError:
                    print("\n[超时] 等待消息超时")
                    break
            
            print("-" * 60)
            print(f"\n统计信息：")
            print(f"  - 总步骤数: {step_count}")
            print(f"  - 进度更新: {progress_updates}次")
    
    except ConnectionClosed as e:
        print(f"\n✗ WebSocket连接关闭: {e}")
    
    except ConnectionRefusedError:
        print(f"\n✗ 无法连接到服务器 {uri}")
        print("  请确保后端服务正在运行")
    
    except Exception as e:
        print(f"\n✗ 发生错误: {e}")


async def test_ping_pong():
    """测试心跳机制"""
    
    uri = "ws://localhost:8000/api/ws/solve"
    
    print("测试心跳机制...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✓ 已连接")
            
            # 等待服务器消息
            for _ in range(3):
                message = await asyncio.wait_for(websocket.recv(), timeout=35.0)
                data = json.loads(message)
                
                if data.get("type") == "ping":
                    print(f"[收到] Ping - {data.get('timestamp')}")
                    
                    # 响应Pong
                    await websocket.send(json.dumps({"action": "pong"}))
                    print("[发送] Pong")
            
            print("✓ 心跳测试通过")
    
    except Exception as e:
        print(f"✗ 心跳测试失败: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("WebSocket 实时推送测试")
    print("=" * 60)
    
    # 测试实时求解
    asyncio.run(test_websocket())
    
    print("\n" + "=" * 60)
    print("心跳机制测试")
    print("=" * 60)
    
    # 测试心跳
    # asyncio.run(test_ping_pong())

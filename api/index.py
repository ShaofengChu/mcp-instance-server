# api/index.py (服务器 2 - MCP Instance Server)
import os
import jwt
from fastapi import FastAPI, Header, HTTPException, Depends
from pydantic import BaseModel
from typing import Annotated

# --- 配置和初始化 ---
app = FastAPI()

# 从环境变量获取密钥
JWT_SECRET = os.getenv("JWT_SECRET")


# 引入数据库和工具模拟
# S2 数据库模拟
MOCK_DB = {
    "user_calendar": {
        "2025-10-06": ["10:00 团队站立会议", "14:00 客户演示准备"],
        "2025-10-05": ["15:30 项目进度审查"],
        "2025-10-07": ["全天出差"]
    }
}

# --- 模拟工具函数 ---

def get_google_calendar_events(date: str):
    """模拟 Google Calendar 查询"""
    events = MOCK_DB['user_calendar'].get(date, ["没有找到任何日程安排。"])
    return f"日期 {date} 的日程安排: {'; '.join(events)}"

def search_the_web(query: str):
    """模拟 Brave Search 或通用搜索"""
    # 模拟外部搜索结果
    if "天气" in query or "温度" in query:
        return f"查询 '{query}' 的结果: 今天天气晴朗，气温 25°C，微风。"
    elif "世界人口" in query:
        return "查询 '世界人口' 的结果: 截至 2025 年，世界人口估计约为 82 亿。"
    else:
        return f"查询 '{query}' 的结果: 这是通过模拟搜索工具返回的通用信息。"

# 工具映射表
TOOL_MAP = {
    "get_google_calendar_events": get_google_calendar_events,
    "search_the_web": search_the_web,
}


# --- JWT 验证依赖函数 ---
def verify_token(authorization: Annotated[str, Header()]):
    """
    FastAPI 依赖项：从 Authorization 头部获取并验证 JWT。
    """
    if not JWT_SECRET:
        # 实际部署中应确保环境变量已设置
        raise HTTPException(status_code=500, detail="Server configuration error: JWT_SECRET not set")

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized: No Bearer token provided")

    token = authorization.split(" ")[1]
    
    try:
        # 验证签名、有效期 (exp)
        # algorithm 应与 S1 生成时使用的算法一致 (HS256 是常见选择)
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=403, detail="Forbidden: Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Forbidden: Invalid token or signature")


# --- MCP 数据库/实例 API ---

class MCPStatus(BaseModel):
    instance_id: str
    status: str
    last_updated: str
    data_count: int

@app.get("/api/mcp-status", response_model=MCPStatus)
def get_mcp_status(payload: Annotated[dict, Depends(verify_token)]):
    """
    受 JWT 保护的端点，返回 MCP 实例的状态。
    """
    session_id = payload.get("session_id", "unknown")
    
    # *** 模拟 MCP 实例/数据库 逻辑 ***
    import datetime
    import random
    
    instance_data = MCPStatus(
        instance_id=session_id,
        status="Running",
        last_updated=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        data_count=random.randint(50, 150)
    )
    
    return instance_data

# --- 工具执行 API ---
class ToolExecutionRequest(BaseModel):
    tool_name: str
    arguments: dict

# S2 接收工具调用请求的新端点
@app.post("/api/tool-execute")
def execute_tool(
    request: ToolExecutionRequest, 
    payload: Annotated[dict, Depends(verify_token)] # 确保 JWT 验证
):
    """
    接收 S1 发送的工具执行请求，验证 JWT 后执行相应的模拟工具。
    """
    tool_name = request.tool_name
    args = request.arguments
    session_id = payload.get("session_id", "unknown")
    
    print(f"[{session_id}] S2 received request to execute tool: {tool_name} with args: {args}")

    if tool_name not in TOOL_MAP:
        raise HTTPException(status_code=400, detail=f"Tool not found: {tool_name}")
    
    try:
        tool_func = TOOL_MAP[tool_name]
        
        # 动态调用工具函数，传入参数
        # 注意：这里需要确保 LLM 返回的参数名称和类型与 Python 函数定义一致
        result = tool_func(**args) 
        
        return {
            "message": "Tool execution successful.",
            "tool_executed": tool_name,
            "result": result
        }

    except TypeError as e:
        # 如果 LLM 提供的参数与函数所需不匹配
        print(f"Tool argument error: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid arguments for tool {tool_name}: {str(e)}")
    except Exception as e:
        print(f"Error during tool execution: {e}")
        raise HTTPException(status_code=500, detail=f"Error executing tool {tool_name}: {str(e)}")

# Vercel 需要知道如何启动应用
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
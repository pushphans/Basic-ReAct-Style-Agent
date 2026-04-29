from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from langchain.messages import HumanMessage
from app.agent.react_agent_graph import workflow, AgentState

router = APIRouter(prefix="/agent", tags=["agent"])


class ResearchRequest(BaseModel):
    query: str


@router.post("/research")
async def research(request: ResearchRequest):
    try:

        initial_state: AgentState = {"messages": [HumanMessage(content=request.query)]}

        final_state: AgentState = await workflow.ainvoke(initial_state)

        return final_state["messages"][-1].content

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

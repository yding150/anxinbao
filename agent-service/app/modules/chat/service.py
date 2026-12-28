from langchain_core.messages import HumanMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.sse import ServerSentEvent

from app.agents.schemas import InsuranceAgentContext
from app.modules.chat.schema import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository


class ChatService:
    def __init__(self,session: AsyncSession, agent: CompiledStateGraph):
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    async def chat_stream(
        self,
        user_id: int,
        request: ChatRequest,
    ):
        thread = await self.repository.find_owned(request.thread_id, user_id)
        if thread is None:
            raise ChatThreadNotFoundError

        _input = {"messages": [HumanMessage(content=request.message)]}

        config = {"configurable": {"thread_id": str(request.thread_id)}}
        context = InsuranceAgentContext(user_id=user_id)

        stream = await self.agent.astream_events(
            _input,
            config,
            context=context,
            version="v3",
        )

        async for message in stream.messages:
            async for text in message.text:
                yield ServerSentEvent(data=text, event="message")

        yield ServerSentEvent(data="[DONE]", event="done")
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from khadajhin import repository
from khadajhin.chitchat import chit_chat
from khadajhin.chitchat.chit_chat import ChitChat
from khadajhin.clarify.clarify_response import ClarifyResponse
from khadajhin.engine.dialogue_engine import DialogueEngine
from khadajhin.knowledge.handler import KnowledgeHandler
from khadajhin.knowledge.provider import (
    ApiOrderProvider,
    FAQProvider,
    ProductProvider,
    RAGProvider,
)
from khadajhin.knowledge.registry import KnowledgeProviderRegistry
from khadajhin.knowledge.responder import KnowledgeResponder
from khadajhin.plan.turn_plan import TurnPlanner
from khadajhin.plan.turn_plan_validation import TurnPlanValidator
from khadajhin.repository.dialogue_repository import DialogueRepository
from khadajhin.service.dialogue_service import DialogueService
from khadajhin.task.action.builder import registry_action
from khadajhin.task.action.registry import ActionRegistry
from khadajhin.task.action.runner import ActionRunner
from khadajhin.task.command.processor import CommandProcessor
from khadajhin.task.flow.executor import FlowExecutor
from khadajhin.task.handler import TaskHandler
from khadajhin.task.lifecycle.responder import TaskLifecycleResponder
from khadajhin.task.response.renderer import ResponseTemplateRender
from khadajhin.utils import database


# 数据库操作session对象
async def get_session():
    async with database.async_session() as session:
        # 暂停
        yield session


# 创建repository
async def get_repository(session: AsyncSession = Depends(get_session)):
    return DialogueRepository(session=session)


# 创建engine对象
async def get_engine():
    turn_planner = TurnPlanner()
    turn_plan_validator = TurnPlanValidator()
    # registry
    registry = ActionRegistry()
    # 调用方法注册action对象到字典里面
    registry_action(registry)
    # action_runner
    action_runner = ActionRunner(registry=registry)
    # flow_executor
    flow_executor = FlowExecutor(
        response_render=ResponseTemplateRender(), action_runner=action_runner
    )
    task_handler = TaskHandler(
        command_processor=CommandProcessor(),
        task_lifecycle=TaskLifecycleResponder(),
        flow_executor=flow_executor,
    )
    clarify_response = ClarifyResponse()
    chit_chat = ChitChat()
    knowledge_registry = KnowledgeProviderRegistry(
        [
            ProductProvider(),
            ApiOrderProvider(),
            FAQProvider(),
            RAGProvider(),
        ]
    )
    knowledge_handler = KnowledgeHandler(
        knowledge_responder=KnowledgeResponder(),
        knowledge_registry=knowledge_registry,
    )
    return DialogueEngine(
        turn_planner=turn_planner,
        turn_plan_validator=turn_plan_validator,
        task_handler=task_handler,
        clarify_response=clarify_response,
        chit_chat=chit_chat,
        knowledge_handler=knowledge_handler,
    )


async def get_dialogue_service(
    dialogue_repository: DialogueRepository = Depends(get_repository),
    dialogue_engine: DialogueEngine = Depends(get_engine),
):
    return DialogueService(engine=dialogue_engine, repository=dialogue_repository)
"""
这个模块是TaskHandler里面实现组件
作用：根据意图识别结果，更新对应state里面数据，返回任务状态变化对象TaskEvent，为后面组件生成中文提示
"""

from khadajhin.domain.state import DialogueState, TaskInstance
from khadajhin.task.command.models import (
    CancelTaskCommand,
    Command,
    ResumeTaskCommand,
    SetSlotsCommand,
    StartFlowCommand,
)
from khadajhin.task.flow.models import Flow, FlowCatalog
from khadajhin.task.lifecycle.models import TaskEvent


class CommandProcessor:
    # commands: 意图识别结果列表
    # state
    async def run(
        self,
        commands: list[Command],
        state: DialogueState,
        flows: FlowCatalog,
    ) -> list[TaskEvent]:
        events: list[TaskEvent] = []
        # 遍历意图识别结果列表，得到每个command，根据不同类型command不同处理
        for command in commands:
            event: TaskEvent = self._execute_command(command, state, flows)
            if event:
                events.append(event)
        return events

    # 处理每个command
    def _execute_command(
        self, command: Command, state: DialogueState, flow_catalog: FlowCatalog
    ) -> TaskEvent:
        # 判断command类型
        if isinstance(command, StartFlowCommand):
            # 获取流程id
            flow_id = command.flow
            # 根据流程id获取flow对象
            flow: Flow = flow_catalog.get_flow_by_id(flow_id)
            # 获取开始类型步骤
            step = flow.get_start_step()
            # 创建当前任务对象
            task = TaskInstance(flow_id=flow_id, step_id=step.id)
            # 更新state对象里面TaskState里面的属性值active和paused
            event: TaskEvent = state.tasks.start(task)
            return event
        # 设置槽位数据前提条件：当前有活跃任务
        if isinstance(command, SetSlotsCommand):
            state.tasks.active.slots.update(command.slots)
            return None
        if isinstance(command, ResumeTaskCommand):
            event: TaskEvent = state.tasks.resume(command.task_id)
            return event
        if isinstance(command, CancelTaskCommand):
            event: TaskEvent = state.tasks.cancel(command.task_id)
            return event

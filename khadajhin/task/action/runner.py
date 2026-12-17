"""
这个模块用于对外调用
在FlowExecutor的action类型步骤调用这个模块方法实现
"""

from khadajhin.domain.state import DialogueState
from khadajhin.task.action.base import Action, ActionCall, ActionResult
from khadajhin.task.action.registry import ActionRegistry


class ActionRunner:
    def __init__(self, registry: ActionRegistry):
        self._registry = registry

    # 对外提供的方法
    # 在FlowExecutor的action类型步骤调用的方法
    # 参数action_call：action步骤里面action属性值
    async def run(self, action_call: ActionCall, state: DialogueState) -> ActionResult:
        # 1.根据YAML中action步骤里面action属性值找到对应action对象
        action_name = action_call.action_name
        action: Action = self._registry.get_action(action_name)
        # 2.找到action对象之后，执行方法远程调用
        # 3.远程调用之后，返回结果
        return await action.run(state)

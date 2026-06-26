class TokenBudgetManager:
    def __init__(self):
        self.budgets = {}

    def set_budget(self, task_id: str, max_tokens: int):
        self.budgets[task_id] = max_tokens

    def get_budget(self, task_id: str):
        return self.budgets.get(task_id, 1000)

    def consume(self, task_id: str, tokens_used: int):
        if task_id not in self.budgets:
            return

        self.budgets[task_id] -= tokens_used
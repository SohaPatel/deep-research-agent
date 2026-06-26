class ModelRouter:

    def __init__(self):
        self.fast_model = "llama-3.1-8b-instant"
        self.smart_model = "llama-3.3-70b-versatile"

    def get_model(self, task_type: str):

        # planning tasks (planner agent)
        if task_type in ["planning", "planner"]:
            return self.fast_model

        # web research tasks (MOST OF YOUR SYSTEM)
        if task_type in ["web_research_agent", "extraction", "research"]:
            return self.fast_model

        # synthesis (FINAL REPORT)
        if task_type in ["synthesis", "final_report"]:
            return self.smart_model

        return self.fast_model
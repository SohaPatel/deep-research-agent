class MockProvider:

    async def generate(self, prompt: str, **kwargs):
        return """{
  "tasks": [
    {
      "id": "mock-task-1",
      "question": "Mock research task",
      "dependencies": [],
      "assigned_agent": "web_research_agent"
    }
  ]
}"""
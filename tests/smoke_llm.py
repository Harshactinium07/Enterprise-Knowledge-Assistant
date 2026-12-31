from time import perf_counter

from enterprise_knowledge_assistant.generation.llm import get_llm


llm = get_llm()

start = perf_counter()

response = llm.invoke(
    "Explain Retrieval Augmented Generation in two sentences."
)

end = perf_counter()

print("Response:", response.content)
print(f"Latency: {end - start:.2f} seconds")
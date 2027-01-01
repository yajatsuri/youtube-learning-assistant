import sys
from typing import TypedDict

from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END

from app.exceptions.custom_exceptions import LLMGenerationError
from app.services.llm_service import llm, answer_transcript_question
from app.services.notes_service import _cached_segments
from app.services.retrieval_service import make_chunks, retrieve_chunks
from app.services.transcript_service import extract_video_id


@tool
def search_transcript(query: str) -> str:
    """Search the video transcript for passages about a topic."""
    return ""


@tool
def get_passage_at(timestamp: str) -> str:
    """Get the transcript passage at a time in m:ss format. Use when the question mentions a time."""
    return ""


class State(TypedDict):
    question: str
    chunks: list
    calls: list
    sources: list
    answer: str


def choose_tool(state: State):
    model = llm.bind_tools([search_transcript, get_passage_at])
    try:
        reply = model.invoke(
            "Call one tool to find evidence for this question about a video: "
            + state["question"]
        )
    except Exception as e:
        if getattr(e, "status_code", None) == 429:
            raise LLMGenerationError("The AI service limit has been reached. Please try again later.")
        raise LLMGenerationError("The AI service request failed. Please try again later.")
    return {"calls": reply.tool_calls}


def passage_at(timestamp: str, chunks: list) -> list:
    total = 0
    for part in timestamp.split(":"):
        total = total * 60 + int(part)
    earlier = [c for c in chunks if (c.get("start_ms") or 0) <= total * 1000]
    return earlier[-1:]


def run_tool(state: State):
    sources = []
    for call in state["calls"][:1]:
        args = call["args"]
        if call["name"] == "get_passage_at":
            try:
                sources = passage_at(str(args.get("timestamp", "")), state["chunks"])
            except ValueError:
                sources = []
        elif call["name"] == "search_transcript" and args.get("query"):
            sources = retrieve_chunks(str(args["query"]), state["chunks"])
    if not sources:  # no tool call or bad arguments: behave like normal RAG
        sources = retrieve_chunks(state["question"], state["chunks"])
    return {"sources": sources}


def write_answer(state: State):
    if not state["sources"]:
        return {"answer": "I couldn't find a relevant passage in this video's transcript."}
    return {"answer": answer_transcript_question(state["question"], state["sources"])}


builder = StateGraph(State)
builder.add_node("choose_tool", choose_tool)
builder.add_node("run_tool", run_tool)
builder.add_node("write_answer", write_answer)
builder.add_edge(START, "choose_tool")
builder.add_edge("choose_tool", "run_tool")
builder.add_edge("run_tool", "write_answer")
builder.add_edge("write_answer", END)
graph = builder.compile()


def run_agent(youtube_url: str, question: str):
    extract_video_id(youtube_url)
    chunks = make_chunks(_cached_segments(youtube_url))
    return graph.invoke({"question": question, "chunks": chunks})


if __name__ == "__main__":
    result = run_agent(sys.argv[1], sys.argv[2])
    print("TOOL CALLS:", [(c["name"], c["args"]) for c in result["calls"]])
    print("SOURCES AT (ms):", [s.get("start_ms") for s in result["sources"]])
    print("ANSWER:", result["answer"])

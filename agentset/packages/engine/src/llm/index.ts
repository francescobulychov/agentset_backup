import { createOpenRouter } from "@openrouter/ai-sdk-provider";
import { LanguageModel } from "ai";

import { DEFAULT_LLM, LLM } from "@agentset/validation";

import { env } from "../env";

const openrouter = createOpenRouter({
  apiKey: env.OPENROUTER_API_KEY,
});

const modelToId: Record<LLM, string> = {
  "openai:gpt-4.1": "openai/gpt-4.1",
  "openai:gpt-5": "openai/gpt-5",
  "openai:gpt-5.1": "openai/gpt-5.1",
  "openai:gpt-5.2": "openai/gpt-5.2",
  "openai:gpt-5-mini": "openai/gpt-5-mini",
  "openai:gpt-5-nano": "openai/gpt-5-nano",
  "google:gemini-3.1-pro-preview": "google/gemini-3.1-pro-preview",
  "qwen:qwen3.6-plus": "qwen/qwen3.6-plus",
};

export const getNamespaceLanguageModel = (
  model: LLM = DEFAULT_LLM,
): LanguageModel => {
  const modelId = modelToId[model];
  return openrouter.languageModel(modelId);
};

"use client";

/**
 * PromptPanel — the main UI for submitting generation prompts.
 * Implements the WorldLabs async flow:
 *   Input prompt → Submit → Poll → Render.
 */

import { useState, useCallback } from "react";
import { Sparkles, Loader2, Globe2, AlertCircle } from "lucide-react";
import { useAetherStore } from "@/lib/store";
import {
  createWorld,
  submitGeneration,
  waitForGeneration,
} from "@/lib/api";

const STYLE_OPTIONS = [
  { value: "cyberpunk", label: "赛博朋克" },
  { value: "fantasy", label: "奇幻世界" },
  { value: "low-poly", label: "低多边形" },
  { value: "realistic", label: "写实风格" },
];

export default function PromptPanel() {
  const {
    phase,
    setPhase,
    prompt,
    setPrompt,
    setWorld,
    setCurrentGeneration,
    setSceneData,
    setError,
    currentGeneration,
  } = useAetherStore();

  const [style, setStyle] = useState("cyberpunk");

  const handleSubmit = useCallback(async () => {
    if (!prompt.trim()) return;

    try {
      // ── 1. Create a world ──────────────────────
      setPhase("submitting");
      setError(null);

      const world = await createWorld({
        name: prompt.slice(0, 64),
        description: prompt,
        lat: 35.6586 + Math.random() * 0.01,
        lon: 139.7454 + Math.random() * 0.01,
      });
      setWorld(world);

      // ── 2. Submit generation job ───────────────
      const gen = await submitGeneration({
        world_id: world.id,
        prompt,
        style,
      });
      setCurrentGeneration(gen);
      setPhase("generating");

      // ── 3. Poll until completion ───────────────
      const result = await waitForGeneration(gen.id, (g) => {
        setCurrentGeneration(g);
      });

      if (result.status === "COMPLETED" && result.result_json) {
        setSceneData(result.result_json);
        setPhase("rendering");
      } else {
        setError(result.error_message || "Generation failed");
        setPhase("error");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
      setPhase("error");
    }
  }, [prompt, style, setPhase, setError, setWorld, setCurrentGeneration, setSceneData]);

  const isDisabled = phase === "submitting" || phase === "generating";

  return (
    <div className="w-full max-w-2xl mx-auto">
      {/* Status Banner */}
      {phase === "generating" && currentGeneration && (
        <div className="mb-4 p-3 bg-aether-surface border border-aether-border rounded-lg flex items-center gap-3 text-aether-cyan text-sm">
          <Loader2 className="w-4 h-4 animate-spin" />
          <span>
            生成中… 状态: <strong>{currentGeneration.status}</strong>
            {" — "}任务 ID: <code className="text-xs">{currentGeneration.id.slice(0, 8)}...</code>
          </span>
        </div>
      )}

      {phase === "error" && (
        <div className="mb-4 p-3 bg-red-950/30 border border-red-800/50 rounded-lg flex items-center gap-3 text-red-400 text-sm">
          <AlertCircle className="w-4 h-4" />
          <span>{useAetherStore.getState().error}</span>
        </div>
      )}

      {/* Input Area */}
      <div className="bg-aether-surface border border-aether-border rounded-xl p-4 shadow-2xl">
        <div className="flex items-center gap-2 mb-3">
          <Globe2 className="w-5 h-5 text-aether-accent" />
          <span className="text-aether-text text-sm font-medium">
            描述你想要创造的世界
          </span>
        </div>

        <textarea
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="浮空的赛博朋克岛屿，霓虹灯光映照着暗色建筑，水晶在空中旋转…"
          disabled={isDisabled}
          rows={3}
          className="w-full bg-aether-bg border border-aether-border rounded-lg px-4 py-3 
                     text-aether-text placeholder-aether-muted resize-none
                     focus:outline-none focus:ring-2 focus:ring-aether-accent/50
                     disabled:opacity-50 transition-all"
        />

        <div className="flex items-center justify-between mt-3">
          {/* Style Selector */}
          <div className="flex gap-2">
            {STYLE_OPTIONS.map((s) => (
              <button
                key={s.value}
                onClick={() => setStyle(s.value)}
                disabled={isDisabled}
                className={`px-3 py-1.5 text-xs rounded-full border transition-all ${
                  style === s.value
                    ? "bg-aether-accent/20 border-aether-accent text-aether-accent"
                    : "border-aether-border text-aether-muted hover:border-aether-accent/50"
                } disabled:opacity-50`}
              >
                {s.label}
              </button>
            ))}
          </div>

          {/* Submit Button */}
          <button
            onClick={handleSubmit}
            disabled={isDisabled || !prompt.trim()}
            className="flex items-center gap-2 px-5 py-2 bg-aether-accent hover:bg-aether-accent/80
                       text-white rounded-lg font-medium text-sm transition-all
                       disabled:opacity-40 disabled:cursor-not-allowed"
          >
            {isDisabled ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Sparkles className="w-4 h-4" />
            )}
            {isDisabled ? "生成中…" : "创造世界"}
          </button>
        </div>
      </div>
    </div>
  );
}

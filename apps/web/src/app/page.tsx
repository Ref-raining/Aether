"use client";

/**
 * Main page — orchestrates the entire UX flow:
 *   1. Prompt input (idle/prompting)
 *   2. Submission + polling (submitting/generating)
 *   3. 3D scene rendering (rendering)
 */

import { Suspense, useEffect } from "react";
import dynamic from "next/dynamic";
import { useAetherStore } from "@/lib/store";
import PromptPanel from "@/components/PromptPanel";
import StatusOverlay from "@/components/StatusOverlay";
import { Loader2 } from "lucide-react";

const SceneRenderer = dynamic(() => import("@/components/SceneRenderer"), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full flex items-center justify-center bg-aether-bg">
      <Loader2 className="w-8 h-8 animate-spin text-aether-accent" />
    </div>
  ),
});

export default function HomePage() {
  const { phase, sceneData } = useAetherStore();

  // Auto-scroll to top on phase change
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  }, [phase]);

  return (
    <main className="relative w-screen h-screen overflow-hidden bg-aether-bg">
      {/* ── Phase: Prompting (idle/prompting/submitting/generating) ── */}
      {(phase === "idle" ||
        phase === "prompting" ||
        phase === "submitting" ||
        phase === "generating" ||
        phase === "error") && (
        <div className="absolute inset-0 z-10 flex flex-col items-center justify-center p-6">
          {/* Header */}
          <div className="mb-8 text-center">
            <h1 className="text-5xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-aether-accent to-aether-cyan mb-2">
              Project Aether
            </h1>
            <p className="text-aether-muted text-sm">
              LBS Generative Archipelago — Powered by WorldLabs AI
            </p>
          </div>

          <PromptPanel />

          {/* Footer hint */}
          <div className="mt-6 text-aether-muted text-xs text-center max-w-md">
            提示：使用具象化描述可获得更佳效果，例如"赛博朋克"、"奇幻森林"、"浮空城堡"等关键词。
          </div>
        </div>
      )}

      {/* ── Phase: Rendering (3D Canvas) ── */}
      {phase === "rendering" && sceneData && (
        <>
          <StatusOverlay />
          <Suspense
            fallback={
              <div className="w-full h-full flex items-center justify-center">
                <Loader2 className="w-8 h-8 animate-spin text-aether-accent" />
              </div>
            }
          >
            <SceneRenderer scene={sceneData} />
          </Suspense>
        </>
      )}
    </main>
  );
}

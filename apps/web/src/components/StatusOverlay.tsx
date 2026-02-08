"use client";

/**
 * StatusOverlay — HUD displayed over the 3D scene.
 * Shows world info, generation status, and player count.
 */

import { useAetherStore } from "@/lib/store";
import { Globe2, Users, Cpu, ArrowLeft } from "lucide-react";

export default function StatusOverlay() {
  const { world, currentGeneration, players, phase, reset } = useAetherStore();

  if (phase !== "rendering") return null;

  const playerCount = Object.keys(players).length;

  return (
    <div className="absolute top-0 left-0 right-0 z-20 pointer-events-none">
      <div className="flex items-start justify-between p-4">
        {/* Left: World Info */}
        <div className="pointer-events-auto bg-aether-bg/80 backdrop-blur-md border border-aether-border rounded-lg px-4 py-3 max-w-xs">
          <div className="flex items-center gap-2 mb-1">
            <Globe2 className="w-4 h-4 text-aether-accent" />
            <span className="text-aether-text text-sm font-medium truncate">
              {world?.name || "Unnamed World"}
            </span>
          </div>
          <p className="text-aether-muted text-xs truncate">
            {currentGeneration?.prompt}
          </p>
        </div>

        {/* Right: Stats */}
        <div className="pointer-events-auto flex gap-2">
          <div className="bg-aether-bg/80 backdrop-blur-md border border-aether-border rounded-lg px-3 py-2 flex items-center gap-2">
            <Users className="w-3.5 h-3.5 text-aether-cyan" />
            <span className="text-aether-text text-xs">{playerCount}</span>
          </div>
          <div className="bg-aether-bg/80 backdrop-blur-md border border-aether-border rounded-lg px-3 py-2 flex items-center gap-2">
            <Cpu className="w-3.5 h-3.5 text-green-400" />
            <span className="text-green-400 text-xs">WebGPU</span>
          </div>
        </div>
      </div>

      {/* Bottom: Back button */}
      <div className="absolute bottom-4 left-4 pointer-events-auto">
        <button
          onClick={reset}
          className="flex items-center gap-2 px-3 py-2 bg-aether-bg/80 backdrop-blur-md
                     border border-aether-border rounded-lg text-aether-muted text-xs
                     hover:text-aether-text hover:border-aether-accent/50 transition-all"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          新世界
        </button>
      </div>
    </div>
  );
}

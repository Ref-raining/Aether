/**
 * Zustand global store for Aether client state.
 */

import { create } from "zustand";
import type { GenerationResponse, SceneData, WorldResponse } from "./api";

export type AppPhase =
  | "idle"        // No world created yet
  | "prompting"   // User is typing a prompt
  | "submitting"  // Sending to API
  | "generating"  // Polling status
  | "rendering"   // Scene loaded, rendering 3D
  | "error";      // Something went wrong

interface AetherState {
  // ── Phase ────────────────────────────────────
  phase: AppPhase;
  setPhase: (phase: AppPhase) => void;

  // ── Current World ────────────────────────────
  world: WorldResponse | null;
  setWorld: (w: WorldResponse) => void;

  // ── Generation ───────────────────────────────
  currentGeneration: GenerationResponse | null;
  setCurrentGeneration: (g: GenerationResponse | null) => void;

  // ── Scene Data (parsed from generation result)
  sceneData: SceneData | null;
  setSceneData: (s: SceneData | null) => void;

  // ── Prompt ───────────────────────────────────
  prompt: string;
  setPrompt: (p: string) => void;

  // ── Error ────────────────────────────────────
  error: string | null;
  setError: (e: string | null) => void;

  // ── Multiplayer Players ──────────────────────
  players: Record<string, PlayerState>;
  updatePlayer: (id: string, state: Partial<PlayerState>) => void;
  removePlayer: (id: string) => void;

  // ── Reset ────────────────────────────────────
  reset: () => void;
}

export interface PlayerState {
  position: [number, number, number];
  rotation: [number, number, number, number];
  action: string;
}

export const useAetherStore = create<AetherState>((set) => ({
  phase: "idle",
  setPhase: (phase) => set({ phase }),

  world: null,
  setWorld: (world) => set({ world }),

  currentGeneration: null,
  setCurrentGeneration: (currentGeneration) => set({ currentGeneration }),

  sceneData: null,
  setSceneData: (sceneData) => set({ sceneData }),

  prompt: "",
  setPrompt: (prompt) => set({ prompt }),

  error: null,
  setError: (error) => set({ error }),

  players: {},
  updatePlayer: (id, state) =>
    set((s) => ({
      players: {
        ...s.players,
        [id]: { ...s.players[id], ...state } as PlayerState,
      },
    })),
  removePlayer: (id) =>
    set((s) => {
      const { [id]: _, ...rest } = s.players;
      return { players: rest };
    }),

  reset: () =>
    set({
      phase: "idle",
      world: null,
      currentGeneration: null,
      sceneData: null,
      prompt: "",
      error: null,
      players: {},
    }),
}));

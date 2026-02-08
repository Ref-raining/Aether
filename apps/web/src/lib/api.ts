/**
 * Aether API client — communicates with FastAPI backend.
 * Implements the WorldLabs-style async generation flow.
 */

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// ── Types ────────────────────────────────────────────────

export interface GenerationRequest {
  world_id: string;
  prompt: string;
  style?: string;
  modifications?: Record<string, unknown>;
}

export interface GenerationResponse {
  id: string;
  world_id: string;
  prompt: string;
  style: string;
  status: "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED";
  result_json?: SceneData | null;
  error_message?: string | null;
  created_at?: string;
  finished_at?: string;
}

export interface WorldResponse {
  id: string;
  owner_id: string;
  name: string;
  description?: string;
  lat?: number;
  lon?: number;
  current_asset_url?: string;
  created_at?: string;
}

export interface WorldNearby {
  id: string;
  name: string;
  description?: string;
  lat: number;
  lon: number;
  distance_m: number;
  current_asset_url?: string;
}

export interface GeoLocateResponse {
  ip: string;
  lat: number;
  lon: number;
  city?: string;
  country?: string;
}

// ── Scene Protocol (WorldLabs JSON) ──────────────────────

export interface SceneData {
  scene: {
    camera: { position: number[]; fov: number };
    environment: {
      sky?: { type: string; args: string[] };
      fog?: { color: string; near: number; far: number };
      physics: { gravity: number[] };
    };
  };
  entities: SceneEntity[];
  metadata?: Record<string, unknown>;
}

export interface SceneEntity {
  name: string;
  type: "mesh" | "gltf_asset" | "light";
  geometry?: string;
  args?: number[];
  url?: string;
  position?: number[];
  scale?: number[];
  material?: Record<string, unknown>;
  animation?: {
    type: string;
    axis?: string;
    speed?: number;
    amplitude?: number;
  };
  physics?: string;
  lightType?: string;
  color?: string;
  intensity?: number;
}

// ── API Functions ────────────────────────────────────────

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `API error ${res.status}`);
  }
  return res.json();
}

/** Create a new world. */
export async function createWorld(data: {
  name: string;
  description?: string;
  lat?: number;
  lon?: number;
}): Promise<WorldResponse> {
  return request<WorldResponse>("/v1/worlds", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

/** Submit a generation job (WorldLabs async pattern). */
export async function submitGeneration(
  data: GenerationRequest
): Promise<GenerationResponse> {
  return request<GenerationResponse>("/v1/generations", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

/** Poll a generation job's status. */
export async function pollGeneration(
  id: string
): Promise<GenerationResponse> {
  return request<GenerationResponse>(`/v1/generations/${id}`);
}

/** Get nearby worlds. */
export async function getNearbyWorlds(
  lat: number,
  lon: number,
  radius = 5000
): Promise<WorldNearby[]> {
  return request<WorldNearby[]>(
    `/v1/worlds/nearby?lat=${lat}&lon=${lon}&radius=${radius}`
  );
}

/** Resolve IP to geo location. */
export async function geoLocate(): Promise<GeoLocateResponse> {
  return request<GeoLocateResponse>("/v1/geo/locate");
}

/**
 * Poll until generation completes or fails.
 * Calls onProgress with each status update.
 */
export async function waitForGeneration(
  generationId: string,
  onProgress?: (gen: GenerationResponse) => void,
  intervalMs = 1000,
  maxAttempts = 60
): Promise<GenerationResponse> {
  for (let i = 0; i < maxAttempts; i++) {
    const gen = await pollGeneration(generationId);
    onProgress?.(gen);

    if (gen.status === "COMPLETED" || gen.status === "FAILED") {
      return gen;
    }

    await new Promise((r) => setTimeout(r, intervalMs));
  }
  throw new Error("Generation timed out");
}

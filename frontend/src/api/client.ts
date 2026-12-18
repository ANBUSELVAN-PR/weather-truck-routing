import type { PlanRequest, PlanResponse } from "./types";

export async function planTrip(request: PlanRequest): Promise<PlanResponse> {
  const response = await fetch("/api/plan", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.error || body.detail || "Unable to plan the trip");
  }
  return body as PlanResponse;
}

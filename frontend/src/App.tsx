import { lazy, Suspense, useState } from "react";
import type { PlanRequest, PlanResponse, RouteOption } from "./api/types";
import { planTrip } from "./api/client";
import TripForm from "./components/TripForm";
import RouteCards from "./components/RouteCards";
import CheckpointList from "./components/CheckpointList";
import Legend from "./components/Legend";
import ForecastSlider from "./components/ForecastSlider";
import styles from "./App.module.css";

const MapView = lazy(() => import("./map/MapView"));

export default function App() {
  const [data, setData] = useState<PlanResponse | null>(null);
  const [selectedId, setSelectedId] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [lastRequest, setLastRequest] = useState<PlanRequest | null>(null);
  const [frame, setFrame] = useState(0);
  const [opacity, setOpacity] = useState(70);
  const [heatmapEnabled, setHeatmapEnabled] = useState(true);

  async function submit(request: PlanRequest) {
    setLastRequest(request);
    setLoading(true);
    setError("");
    try {
      const response = await planTrip(request);
      setData(response);
      setSelectedId(response.recommendation.routeId);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to plan the trip");
    } finally {
      setLoading(false);
    }
  }

  const selectedRoute: RouteOption | undefined = data?.routes.find(route => route.id === selectedId);

  return <main className={styles.app}>
    <aside className={styles.panel}>
      <header className={styles.header}><h1>Truck Weather Router</h1></header>
      <section className={styles.section}><TripForm loading={loading} onSubmit={submit} /></section>
      {loading && <section className={styles.section}><p className={styles.status}>Resolving locations and comparing truck routes...</p></section>}
      {error && <section className={styles.section}><p className={styles.error}>{error}</p><button type="button" onClick={() => lastRequest && submit(lastRequest)}>Retry</button></section>}
      {data && <>
        {data.warnings.map(warning => <section className={styles.section} key={warning}><p className={styles.warning}>{warning}</p></section>)}
        <section className={`${styles.section} ${data.recommendation.safe ? "" : styles.unsafe}`}><div className={styles.recommendation}><strong>{data.recommendation.safe ? "Recommended route" : "Do not travel"}</strong><p>{data.recommendation.reason}</p></div></section>
        <section className={styles.section}><RouteCards routes={data.routes} selectedId={selectedId} recommendedId={data.recommendation.routeId} onSelect={setSelectedId} /></section>
        {selectedRoute && <section className={styles.section}><h2>Selected checkpoints</h2><CheckpointList checkpoints={selectedRoute.checkpoints} /></section>}
        <section className={styles.section}><Legend /></section>
      </>}
      {!data && !loading && !error && <section className={styles.section}><p className={styles.status}>Enter a trip to compare routes and arrival-time weather.</p></section>}
    </aside>
    <div className={styles.map}><Suspense fallback={<div className={styles.status}>Loading map...</div>}><MapView routes={data?.routes ?? []} selectedId={selectedId} heatmap={data?.heatmap ?? null} frame={frame} opacity={opacity} heatmapEnabled={heatmapEnabled} onSelect={setSelectedId} /></Suspense>{data?.heatmap && <ForecastSlider frame={frame} startTime={data.heatmap.startTime} opacity={opacity} enabled={heatmapEnabled} onFrame={setFrame} onOpacity={setOpacity} onEnabled={setHeatmapEnabled} />}</div>
  </main>;
}

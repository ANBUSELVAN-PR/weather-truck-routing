import { useEffect, useRef } from "react";
import maplibregl, { type Map } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import type { RouteOption } from "../api/types";
import { riskColor } from "../lib/riskColors";

interface Props { routes: RouteOption[]; selectedId: string; onSelect: (id: string) => void }

export default function MapView({ routes, selectedId, onSelect }: Props) {
  const container = useRef<HTMLDivElement>(null);
  const mapRef = useRef<Map | null>(null);

  useEffect(() => {
    if (!container.current || mapRef.current) return;
    const map = new maplibregl.Map({ container: container.current, style: "https://tiles.openfreemap.org/styles/liberty", center: [-98, 38], zoom: 3 });
    mapRef.current = map;
    map.addControl(new maplibregl.NavigationControl(), "top-right");
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    const update = () => {
      const routeFeatures = routes.map(route => ({ type: "Feature" as const, properties: { id: route.id, selected: route.id === selectedId }, geometry: route.geometry }));
      const checkpointFeatures = routes.find(route => route.id === selectedId)?.checkpoints.map(checkpoint => ({ type: "Feature" as const, properties: { level: checkpoint.level, mile: checkpoint.mile, eta: checkpoint.eta, windMph: checkpoint.windMph, rainInHr: checkpoint.rainInHr, snowInHr: checkpoint.snowInHr, reasons: checkpoint.reasons.join("; ") }, geometry: { type: "Point" as const, coordinates: [checkpoint.lon, checkpoint.lat] } })) ?? [];

      const routeData: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: routeFeatures };
      const checkpointData: GeoJSON.FeatureCollection = { type: "FeatureCollection", features: checkpointFeatures };
      const routesSource = map.getSource("routes") as maplibregl.GeoJSONSource | undefined;
      const checkpointsSource = map.getSource("checkpoints") as maplibregl.GeoJSONSource | undefined;
      if (routesSource) routesSource.setData(routeData); else map.addSource("routes", { type: "geojson", data: routeData });
      if (checkpointsSource) checkpointsSource.setData(checkpointData); else map.addSource("checkpoints", { type: "geojson", data: checkpointData });

      if (!map.getLayer("route-lines")) {
        map.addLayer({ id: "route-lines", type: "line", source: "routes", paint: { "line-color": "#8a9aa1", "line-width": 2, "line-opacity": 0.9 } });
        map.on("click", "route-lines", event => { const id = event.features?.[0]?.properties.id as string | undefined; if (id) onSelect(id); });
      }
      map.setPaintProperty("route-lines", "line-color", ["match", ["get", "id"], selectedId, "#0b6577", "#8a9aa1"]);
      map.setPaintProperty("route-lines", "line-width", ["match", ["get", "id"], selectedId, 5, 2]);
      if (!map.getLayer("checkpoint-circles")) {
        map.addLayer({ id: "checkpoint-circles", type: "circle", source: "checkpoints", paint: { "circle-radius": 6, "circle-color": ["match", ["get", "level"], 0, riskColor(0), 1, riskColor(1), 2, riskColor(2), 3, riskColor(3), riskColor(4)], "circle-stroke-width": 1, "circle-stroke-color": "#fff" } });
        map.on("click", "checkpoint-circles", event => { const feature = event.features?.[0]; if (!feature) return; const properties = feature.properties; const popup = new maplibregl.Popup().setHTML(`<strong>${properties.level === 4 ? "No Travel" : "Risk level " + properties.level}</strong><br>ETA: ${new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(new Date(properties.eta))}<br>Wind: ${properties.windMph} mph<br>Rain: ${properties.rainInHr} in/hr<br>Snow: ${properties.snowInHr} in/hr<br>${properties.reasons}`); popup.setLngLat(event.lngLat).addTo(map); });
      }

      if (routeFeatures.length) {
        const bounds = new maplibregl.LngLatBounds();
        routes.forEach(route => route.geometry.coordinates.forEach(point => bounds.extend(point as [number, number])));
        map.fitBounds(bounds, { padding: 48, duration: 700 });
      }
    };
    if (map.isStyleLoaded()) update(); else map.once("load", update);
  }, [routes, selectedId, onSelect]);

  return <div ref={container} style={{ width: "100%", height: "100%" }} />;
}

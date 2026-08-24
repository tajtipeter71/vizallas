import { useEffect, useRef } from "react";
import {
  CircleMarker,
  MapContainer,
  Popup,
  TileLayer,
  Tooltip,
  useMap,
} from "react-leaflet";
import type { Station } from "../types";
import { levelColor } from "../util";

interface Props {
  stations: Station[];
  selected: string | null;
  onSelect: (code: string) => void;
}

/** A térképet a kiválasztott állomásra mozgatja (középre állít). */
function MapController({ station }: { station: Station | null }) {
  const map = useMap();
  const first = useRef(true);
  useEffect(() => {
    if (!station || station.lat === null || station.lon === null) return;
    const { lat, lon } = station;
    if (!Number.isFinite(lat) || !Number.isFinite(lon)) return;
    const current = map.getZoom();
    const zoom = Math.max(Number.isFinite(current) ? current : 6, 9);
    if (first.current) {
      // Első pozicionálás: azonnali setView – a mount-idői flyTo NaN-t okozhat.
      first.current = false;
      map.setView([lat, lon], zoom);
    } else {
      map.flyTo([lat, lon], zoom, { duration: 0.6 });
    }
  }, [station, map]);
  return null;
}

export default function StationMap({ stations, selected, onSelect }: Props) {
  const withCoords = stations.filter((s) => s.lat !== null && s.lon !== null);
  const selectedStation = stations.find((s) => s.code === selected) ?? null;

  return (
    <MapContainer center={[47.2, 19.4]} zoom={6} scrollWheelZoom className="map">
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <MapController station={selectedStation} />
      {withCoords.map((st) => {
        const isSel = st.code === selected;
        return (
          <CircleMarker
            key={st.code}
            center={[st.lat as number, st.lon as number]}
            radius={isSel ? 9 : 6}
            pathOptions={{
              color: isSel ? "#dc2626" : "#1e3a8a",
              weight: isSel ? 3 : 1,
              fillColor: levelColor(st.latest_cm),
              fillOpacity: 0.85,
            }}
            eventHandlers={{ click: () => onSelect(st.code) }}
          >
            {/* A kiválasztott címkéje állandóan látszik, a többié hoverre. */}
            <Tooltip key={isSel ? "perm" : "hover"} permanent={isSel} direction="top">
              {st.name}
              {isSel && st.latest_cm !== null ? ` · ${st.latest_cm} cm` : ""}
            </Tooltip>
            <Popup>
              <strong>{st.name}</strong> ({st.river})
              <br />
              {st.latest_cm === null
                ? "nincs adat"
                : `${st.latest_cm} cm (${st.latest_date})`}
            </Popup>
          </CircleMarker>
        );
      })}
    </MapContainer>
  );
}

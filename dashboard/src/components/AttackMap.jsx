import { CircleMarker, MapContainer, Popup, TileLayer } from 'react-leaflet'

// Circle area (not radius) scales with connections, so a 10x busier
// attacker doesn't look 10x wider -- it looks 10x more "area", which
// reads better on a map with hundreds of overlapping points.
const MIN_RADIUS = 4
const MAX_RADIUS = 28

function radiusFor(connections, maxConnections) {
  if (maxConnections <= 0) return MIN_RADIUS
  const scale = Math.sqrt(connections / maxConnections)
  return MIN_RADIUS + scale * (MAX_RADIUS - MIN_RADIUS)
}

export function AttackMap({ attackers }) {
  const maxConnections = attackers.reduce((max, a) => Math.max(max, a.connections), 0)

  return (
    <div className="h-[460px] overflow-hidden border border-line">
      <MapContainer
        center={[20, 10]}
        zoom={2}
        minZoom={2}
        worldCopyJump
        className="h-full w-full"
      >
        <TileLayer
          attribution="Tiles &copy; Esri"
          url="https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}"
        />
        {attackers.map((a, i) => (
          <CircleMarker
            key={`${a.ip}-${i}`}
            center={[a.lat, a.lon]}
            radius={radiusFor(a.connections, maxConnections)}
            pathOptions={{
              color: '#d99a4e',
              fillColor: '#d99a4e',
              fillOpacity: 0.3,
              weight: 1,
            }}
          >
            <Popup>
              <div className="font-mono text-sm">
                <p className="font-semibold">{a.ip}</p>
                <p>
                  {a.city ? `${a.city}, ` : ''}
                  {a.country}
                </p>
                <p className="text-ink-dim">{a.isp}</p>
                <p className="mt-1">
                  <span className="text-accent">{a.connections}</span> connections
                </p>
              </div>
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </div>
  )
}

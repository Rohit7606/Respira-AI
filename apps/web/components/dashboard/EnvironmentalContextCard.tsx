import type { EnvironmentalData } from "@/lib/api/generated"

export function EnvironmentalContextCard({data}:{data: EnvironmentalData | null}) {
    return <section className="bg-teal-50 rounded-xl p-5 text-sm text-teal-950">
        <h2 className="font-semibold mb-2">Environmental context</h2>
        {data ? <p>OpenWeather · AQI {data.aqi}/5 · PM2.5 {data.pm25} µg/m³ · {data.temperature} °C · Humidity {data.humidity}%</p>
              : <p>Weather unavailable. The score uses a fixed pollution scenario.</p>}
    </section>
}

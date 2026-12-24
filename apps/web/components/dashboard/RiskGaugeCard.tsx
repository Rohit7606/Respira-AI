import { Card } from "@/components/ui/card"

export function RiskGaugeCard({riskScore, threshold}: {riskScore:number, threshold:number}) {
    const percent = riskScore * 100
    return <Card className="flex flex-col gap-4 p-6 text-center items-center">
        <h2 className="text-xl font-semibold text-teal-950">Respiratory model score</h2>
        <div className="rounded-full p-3" style={{background:
            `conic-gradient(#087f71 ${percent}%, #e0f2ef 0)`}}>
            <div className="size-36 bg-white rounded-full grid place-items-center text-3xl font-bold text-teal-950">
                {percent.toFixed(1)}%
            </div>
        </div>
        <p>{riskScore >= threshold ? "At or above" : "Below"} the {(threshold*100).toFixed(0)}% model cutoff</p>
        <p className="text-sm text-slate-600">Synthetic target · Fixed pollution index 50 · No clinical probability</p>
    </Card>
}

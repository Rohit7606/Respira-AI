'use client'

import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useEffect, useState } from 'react'
import { supabase } from '@/lib/supabase'

export function QueryProvider({ children }: { children: React.ReactNode }) {
    const [queryClient] = useState(() => new QueryClient())

    useEffect(() => {
        let owner: string | null | undefined
        const { data } = supabase.auth.onAuthStateChange((event, session) => {
            const next = session?.user.id ?? null
            if (event === "SIGNED_OUT" || (owner && owner !== next)) {
                queryClient.clear()
                window.location.replace("/auth")
            }
            owner = next
        })
        return () => data.subscription.unsubscribe()
    }, [queryClient])

    return (
        <QueryClientProvider client={queryClient}>
            {children}
        </QueryClientProvider>
    )
}

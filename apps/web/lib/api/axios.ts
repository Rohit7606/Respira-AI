import axios from "axios"
import { supabase } from "@/lib/supabase"

export const customInstance = axios.create({
    baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
    timeout: 30000,
})

customInstance.interceptors.request.use(async config => {
    const { data: { session } } = await supabase.auth.getSession()
    if (!session) throw new Error("Sign in required")
    config.headers.Authorization = `Bearer ${session.access_token}`
    return config
})

export default customInstance

import type { Metadata } from "next";
import "@fontsource-variable/inter";
import "@fontsource-variable/outfit";
import "./globals.css";
import { QueryProvider } from '@/components/providers/query-provider'
import { Toaster } from '@/components/ui/sonner'
import { NuqsAdapter } from 'nuqs/adapters/next/app'

export const metadata: Metadata = {
  title: "Respira-AI",
  description: "AI-Powered Respiratory Risk Assessment",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body
        className={"antialiased font-sans"}
      >
        <QueryProvider>
          <NuqsAdapter>
            {children}
          </NuqsAdapter>
          <Toaster richColors />
        </QueryProvider>
      </body>
    </html>
  );
}

import "./globals.css"
import SiteHeader from "../components/SiteHeader"
import Toast from "../components/Toast"
import AuthBootstrap from "../components/AuthBootstrap"

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <AuthBootstrap />
        <SiteHeader />
        <main className="mx-auto max-w-6xl px-4 py-6">{children}</main>
        <Toast />
      </body>
    </html>
  )
}


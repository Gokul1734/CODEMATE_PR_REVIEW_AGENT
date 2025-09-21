import "./globals.css";
import Sidebar from "@/components/layout/Sidebar";

export const metadata = {
  title: "AI PR Reviewer Dashboard",
  description: "Dashboard for an AI-powered Pull Request (PR) Review Agent.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" data-theme="corporate">
      <body className="flex min-h-screen bg-base-100 font-sans">
        <Sidebar />
        <main className="flex-1 p-4 sm:p-6 md:p-8 overflow-y-auto">
          {children}
        </main>
      </body>
    </html>
  );
}
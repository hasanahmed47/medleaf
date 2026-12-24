import '@fontsource-variable/newsreader/opsz.css'
import '@fontsource-variable/public-sans/index.css'
import '@fontsource/ibm-plex-mono/400.css'
import '@fontsource/ibm-plex-mono/500.css'
import './globals.css'

export const metadata = {
  title: 'MedLeaf | Medicine leaflet assistant',
  description:
    'Ask about a medicine and get an answer taken only from its official FDA label, with the section cited.',
}

export const viewport = {
  themeColor: '#0d1f1a',
}

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}

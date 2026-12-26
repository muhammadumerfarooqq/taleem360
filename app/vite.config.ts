import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import basicSsl from '@vitejs/plugin-basic-ssl'

// `npm run dev` is plain http. `npm run dev:https` serves https with a self-signed certificate,
// which phones need before the browser allows the live camera on a Wi-Fi address.
//
// Dev server only (not the build, not `vite preview`): /recognition/... is passed on to the recognition server on this
// computer. A phone on the Wi-Fi then only talks to Vite, and the recognition server stays on 127.0.0.1.
// To use it, set VITE_RECOGNITION_URL=/recognition (see README, "Test the recognition server on a phone").
export default defineConfig(({ mode, command, isPreview }) => ({
  plugins: [react(), ...(mode === 'https' ? [basicSsl()] : [])],
  server:
    command === 'serve' && !isPreview
      ? {
          proxy: {
            '^/recognition/api/v1/(health|recognize)$': {
              target: 'http://127.0.0.1:8000',
              changeOrigin: true,
              rewrite: (path) => path.replace(/^\/recognition/, ''),
            },
          },
        }
      : undefined,
}))

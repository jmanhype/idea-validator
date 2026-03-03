/** @type {import 'next'} */
import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Idea Validator',
  description: 'Simple, fast business idea validation platform',
}

export default function RootLayout({
  children: [
    {
      name: 'dashboard',
      href: '/dashboard',
    },
    {
      name: 'upload',
      href: '/upload',
    },
  ],
})

export default function RootLayout({
  children: [
    {
      name: 'dashboard',
      href: '/dashboard',
    },
    {
      name: 'upload',
      href: '/upload',
    },
  ],
})

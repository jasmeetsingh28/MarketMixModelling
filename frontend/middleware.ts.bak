import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

export function middleware(request: NextRequest) {
  // In a real app, we would check for a valid session token
  // For this demo, we'll just check if there's a simulated session in localStorage
  
  // Note: In a real app with Next.js, you'd use cookies instead of localStorage
  // since localStorage is not available in middleware (client-side only)
  // This is just for demonstration purposes
  
  const isAuthenticated = request.cookies.get('auth')?.value === 'authenticated';
  
  // Protect dashboard routes
  if (
    (request.nextUrl.pathname.startsWith('/dashboard') ||
    request.nextUrl.pathname.startsWith('/optimizer')) && 
    !isAuthenticated
  ) {
    return NextResponse.redirect(new URL('/', request.url));
  }
  
  // Redirect authenticated users from login page to dashboard
  if (request.nextUrl.pathname === '/' && isAuthenticated) {
    return NextResponse.redirect(new URL('/dashboard', request.url));
  }
  
  return NextResponse.next();
}

export const config = {
  matcher: ['/', '/dashboard/:path*', '/optimizer/:path*'],
};
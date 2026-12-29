/** Mocked. A real app would read this from the auth session, never from the referrer or URL. */
export function useSession() {
  return { signedIn: true };
}

export function passwordRules(password: string) {
  return [
    { label: 'At least 7 characters', ok: [...password].length >= 7 },
    { label: 'An uppercase letter', ok: /\p{Lu}/u.test(password) },
    { label: 'A symbol, e.g. ! ? # @', ok: /[^\p{L}\p{N}\s]/u.test(password) },
  ]
}

export const isStrongPassword = (password: string) => passwordRules(password).every((r) => r.ok)

/** Проверка адреса как на сервере (в т.ч. admin@repair.local). */
const LAB_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function isLabEmail(value: string): boolean {
  const s = value.trim().toLowerCase();
  return s.length <= 320 && LAB_EMAIL.test(s);
}

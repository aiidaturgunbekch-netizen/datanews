/**
 * Контакты редакции DataNews.
 * WhatsApp и Telegram — один номер редакции: +996 997 000365.
 * Telegram: по номеру телефона ссылка t.me/+<номер> открывает чат, только если в настройках
 * конфиденциальности Telegram разрешено находить аккаунт по номеру. Для надёжной ссылки
 * нужен публичный username — впишите его в telegramUsername (без @), и кнопка поведёт на t.me/<username>.
 */
export const CONTACTS = {
  whatsappPhone: '+996 997 000365',
  whatsappUrl: 'https://wa.me/996997000365',
  telegramPhone: '+996 997 000365',
  telegramUsername: '',
  telegramPhoneUrl: 'https://t.me/+996997000365',
  instagramHandle: '@data.news.kg',
  instagramUrl: 'https://www.instagram.com/data.news.kg/',
  youtubeHandle: '@datanewskg',
  youtubeUrl: 'https://www.youtube.com/@datanewskg',
};

export const telegramUrl = () => (CONTACTS.telegramUsername ? `https://t.me/${CONTACTS.telegramUsername}` : CONTACTS.telegramPhoneUrl);

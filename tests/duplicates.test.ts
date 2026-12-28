/** Защита от дублей: разные новости из одной ленты не должны отклоняться, повторы — должны */
import { describe, it } from 'node:test';
import assert from 'node:assert/strict';
import { findDuplicate } from '../api/_lib/announcements';
import type { Announcement } from '../src/types';

let n = 0;
const ann = (ru: string, startDate: string, city: string, eventSourceUrl: string) =>
  ({ id: `a${++n}`, title: { ru, kg: ru, en: ru }, startDate, city, eventSourceUrl }) as unknown as Announcement;
const dup = (a: Announcement, b: Announcement) => Boolean(findDuplicate(a, [b]));

describe('дубли публикаций', () => {
  it('разные новости с одной страницы предупреждений и из одного канала — не дубли', () => {
    const alarms = 'https://www.meteo.kg/ru/alarms';
    assert.equal(dup(ann('Штормовое предупреждение: метели и лавины в горах до 29 декабря', '2026-12-27', 'issykkul', alarms), ann('Лавины и гололёд в горах с 6 по 8 ноября', '2026-11-06T00:00', 'all', alarms)), false);
    const tg = 'https://t.me/s/bishkekmeria';
    assert.equal(dup(ann('Бишкек: в центре города открылась новогодняя ярмарка «Северное сияние»', '2026-12-28', 'bishkek', tg), ann('Бишкек: в городских угольных складах продолжают продавать твёрдое топливо', '2026-12-28T00:00', 'bishkek', tg)), false);
  });
  it('отключения в разных территориях с одной страницы — не дубли', () => {
    const u = 'https://bipes.nesk.kg/ru/abonentam/perechen-uchastkov-rabot/data-27-28122026-g/';
    assert.equal(dup(ann('28 декабря отключат свет в Аламединском районе', '2026-12-28', 'chui', u), ann('Бишкек, 28 декабря: плановые отключения света', '2026-12-28', 'bishkek', u)), false);
    assert.equal(dup(ann('28 декабря плановые отключения света: Ош', '2026-12-28', 'osh', ''), ann('28 декабря плановые отключения света: Бишкек', '2026-12-28', 'bishkek', '')), false);
  });
  it('та же конкретная новость — дубль, даже с другим заголовком и видом ссылки', () => {
    assert.equal(dup(ann('Один заголовок', '2026-12-22', 'all', 'https://www.bishkek.gov.kg/ru/post/35077/'), ann('Совсем другой текст', '2026-12-25', 'bishkek', 'https://bishkek.gov.kg/ru/post/35077')), true);
    assert.equal(dup(ann('Один заголовок', '2026-12-22', 'all', 'https://t.me/s/gnskg/6397'), ann('Совсем другой текст', '2026-12-25', 'all', 'https://t.me/gnskg/6397')), true);
    assert.equal(dup(ann('Один заголовок', '2026-12-22', 'all', 'https://openai.com/index/voyager'), ann('Совсем другой текст', '2026-12-25', 'all', 'https://openai.com/index/voyager')), true);
  });
  it('повтор того же предупреждения из ленты в тот же день — дубль', () => {
    const u = 'https://www.meteo.kg/ru/alarms';
    assert.equal(dup(ann('Штормовое предупреждение: метели и лавины в горах', '2026-12-27', 'all', u), ann('Штормовое предупреждение: лавины и метели в горах до 29 декабря', '2026-12-27', 'issykkul', u)), true);
  });
  it('почти одинаковый заголовок в тот же день с другого сайта — дубль', () => {
    assert.equal(dup(ann('В Бишкеке открылся новый парк', '2026-12-27', 'bishkek', 'https://a.kg/news/1'), ann('В Бишкеке открылся новый парк!', '2026-12-27', 'bishkek', 'https://b.kg/news/2')), true);
  });
});

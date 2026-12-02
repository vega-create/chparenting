import { defineCollection, z } from 'astro:content';

const posts = defineCollection({
  type: 'content',
  schema: z.object({
    title: z.string(),
    description: z.string(),
    publishDate: z.coerce.date(),
    category: z.string(),
    tags: z.array(z.string()).default([]),
    image: z.string().optional(),
    imageAlt: z.string().optional(),
    draft: z.boolean().default(false),
    faq: z.array(z.object({
      q: z.string(),
      a: z.string(),
    })).optional(),
    // 文章內商品卡（聯盟分潤），見 components/ProductPicks.astro
    products: z.array(z.object({
      name: z.string(),
      url: z.string(),
      price: z.number().optional(),
      image: z.string().optional(),
      note: z.string().optional(),
      shop: z.string().optional(),   // 通路名，預設「酷澎」；通路王連結一律寫「品牌官網」（不出現通路王字樣）
      cta: z.string().optional(),    // 按鈕文字，預設「到＜通路＞看看」
    })).optional(),
    productsTitle: z.string().optional(),
    productsIntro: z.string().optional(),
  }),
});

export const collections = { posts };

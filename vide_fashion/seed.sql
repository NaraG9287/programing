DROP POLICY IF EXISTS "공개 카테고리 조회" ON public.categories;
CREATE POLICY "공개 카테고리 조회" ON public.categories
  FOR SELECT TO anon, authenticated USING (true);
DROP POLICY IF EXISTS "공개 상품 조회" ON public.products;
CREATE POLICY "공개 상품 조회" ON public.products
  FOR SELECT TO anon, authenticated USING (is_active);
DROP POLICY IF EXISTS "활성 상품 옵션 조회" ON public.product_options;
CREATE POLICY "활성 상품 옵션 조회" ON public.product_options
  FOR SELECT TO anon, authenticated USING
  (EXISTS (SELECT 1 FROM public.products p
    WHERE p.id = product_options.product_id AND p.is_active));
DROP POLICY IF EXISTS "활성 상품 이미지 조회" ON public.product_images;
CREATE POLICY "활성 상품 이미지 조회" ON public.product_images
  FOR SELECT TO anon, authenticated USING
  (EXISTS (SELECT 1 FROM public.products p
    WHERE p.id = product_images.product_id AND p.is_active));
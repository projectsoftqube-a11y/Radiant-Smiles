import type { Metadata } from "next";
import { Areas } from "@/components/sections/home/Areas";
import { Doctors } from "@/components/sections/home/Doctors";
import { Emergency } from "@/components/sections/home/Emergency";
import { Family } from "@/components/sections/home/Family";
import { Faq } from "@/components/sections/home/Faq";
import { FinalCta } from "@/components/sections/home/FinalCta";
import { Hero } from "@/components/sections/home/Hero";
import { Hours } from "@/components/sections/home/Hours";
import { LocationMap } from "@/components/sections/home/LocationMap";
import { Insurance } from "@/components/sections/home/Insurance";
import { Membership } from "@/components/sections/home/Membership";
import { Offers } from "@/components/sections/home/Offers";
import { Reviews } from "@/components/sections/home/Reviews";
import { Services } from "@/components/sections/home/Services";
import { ServiceMarquee } from "@/components/sections/home/ServiceMarquee";
import { Technology } from "@/components/sections/home/Technology";
import { JsonLd } from "@/components/ui/JsonLd";
import { homeAreas, homeFaqs, homeMeta, homeServices } from "@/content/pages/home";
import { dentistEntity, dentistPeople, faqPage, graph, webPageEntity, websiteEntity } from "@/lib/schema";
import { buildMetadata } from "@/lib/seo";

export const metadata: Metadata = {
  ...buildMetadata(homeMeta),
  // Google Search Console verification (user, 29 Dec 2026): renders <meta name="google-site-verification">.
  verification: { google: "5-K5fTL09yIPjA1cVxJ4k5oChi3TgSsc8AbwCnEUTW0" },
  // Google Business Profile website verification (user, 14 Dec 2026): homepage <head> only.
  // The second tag was issued for www.radiant-smiles.com; the third and fourth were added by the user on 22 Dec 2026. All are kept.
  other: {
    "business-profile-verification": [
      "y3IOMeJRwJ3XMsmHZ96yIojPTA-ribdIKrFNeoK1hv8",
      "ZY6W2owBhMicERodWlNH1XclM-LLiX2-cPWrWrK3AJA",
      "xKc4XcxC9Z29QbNb2E7tHdli1M0NDr9rGA-5U7G9Ou0",
      "ZajazxsDiLW-DYes1Ddf7joCz30VGTIymn1VqI-f-1I",
    ],
  },
};

/** Handoff 3a: the only page that carries the full Dentist entity. */
const coreSchema = graph(
  dentistEntity({ areaServed: homeAreas.schemaAreas, serviceGroups: homeServices.groups }),
  dentistPeople(),
  websiteEntity(),
  webPageEntity({ path: homeMeta.path, name: homeMeta.title, description: homeMeta.description }),
);

/** Handoff 3b: FAQPage, identical to the visible questions and answers. */
const faqSchema = graph(faqPage({ path: homeMeta.path, items: homeFaqs.items }));

/** Section order follows 02 Content.md. */
export default function HomePage() {
  return (
    <>
      <JsonLd data={coreSchema} />
      <JsonLd data={faqSchema} />
      <Hero />
      <ServiceMarquee />
      <Family />
      <Hours />
      <Offers />
      <Services />
      <Membership />
      <Insurance />
      <Doctors />
      <Technology />
      <Emergency />
      <Reviews />
      <Areas />
      <Faq />
      <FinalCta />
      <LocationMap />
    </>
  );
}

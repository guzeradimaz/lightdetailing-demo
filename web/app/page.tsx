import Calculator from '@/components/Calculator';
import { LeadProvider } from '@/components/Lead';
import { Contacts, DemoBar, Footer, Header, Hero, Perks, Report, Works } from '@/components/Sections';

export default function Home() {
  return (
    <LeadProvider>
      <Header />
      <main>
        <Hero />
        <Calculator />
        <Report />
        <Works />
        <Perks />
        <Contacts />
      </main>
      <Footer />
      <DemoBar />
    </LeadProvider>
  );
}

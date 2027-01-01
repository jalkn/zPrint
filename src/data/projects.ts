export interface JakoProject {
  slug: string;
  label: string;
  title: string;
  specs: string;
  concept: string;
  diagram: string;
  animation: string;
  audioFreqs: number[];
  icon: 'cards';
}

export const PROJECTS: JakoProject[] = [
  {
    slug: 'business-cards',
    label: 'CARDS',
    title: 'BUSINESS CARDS',
    specs: '9 × 5 CM · 4×0 / 4×4',
    concept: 'Design your business card.',
    diagram: '/projects/business-cards/diagram.svg',
    animation: '/projects/business-cards/animation.svg',
    audioFreqs: [],
    icon: 'cards',
  },
];

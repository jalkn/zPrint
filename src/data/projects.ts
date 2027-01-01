export interface JakoProject {
  slug: string;
  label: string;
  title: string;
  specs: string;
  size: string;
  sizeVertical: string;
  diagram: string;
  diagramWhite: string;
  animation: string;
  animationWhite: string;
  icon: 'cards' | 'flyers';
}

export const PROJECTS: JakoProject[] = [
  {
    slug: 'business-cards',
    label: 'CARDS',
    title: 'BUSINESS CARDS',
    specs: '9 × 5 CM · 4×0 / 4×4',
    size: '9 × 5 CM',
    sizeVertical: '5 × 9 CM',
    diagram: '/projects/business-cards/diagram.svg',
    diagramWhite: '/projects/business-cards/diagram-white.svg',
    animation: '/projects/business-cards/animation.svg',
    animationWhite: '/projects/business-cards/animation-white.svg',
    icon: 'cards',
  },
  {
    slug: 'flyers',
    label: 'FLYERS',
    title: 'FLYERS',
    specs: '14 × 21 CM · 4×0 / 4×4',
    size: '14 × 21 CM',
    sizeVertical: '21 × 14 CM',
    diagram: '/projects/flyers/diagram.svg',
    diagramWhite: '/projects/flyers/diagram-white.svg',
    animation: '/projects/flyers/animation.svg',
    animationWhite: '/projects/flyers/animation-white.svg',
    icon: 'flyers',
  },
];

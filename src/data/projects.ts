export interface JakoProject {
  slug: string;
  label: string;
  title: string;
  specs: string;
  size: string;
  sizeVertical: string;
  diagram: string;
  animation: string;
  icon: 'cards' | 'flyers';
}

export const PROJECTS: JakoProject[] = [
  {
    slug: 'business-cards',
    label: 'CARDS',
    title: 'BUSINESS CARDS',
    specs: '9 × 5 CM',
    size: '9 × 5 CM',
    sizeVertical: '5 × 9 CM',
    diagram: '/zPrint/projects/business-cards/diagram.svg',
    animation: '/zPrint/projects/business-cards/animation.svg',
    icon: 'cards',
  },
  {
    slug: 'flyers',
    label: 'FLYERS',
    title: 'FLYERS',
    specs: '14 × 21 CM',
    size: '14 × 21 CM',
    sizeVertical: '21 × 14 CM',
    diagram: '/zPrint/projects/flyers/diagram.svg',
    animation: '/zPrint/projects/flyers/animation.svg',
    icon: 'flyers',
  },
  {
    slug: 'posters',
    label: 'POSTERS',
    title: 'POSTERS',
    specs: '47 × 32 CM',
    size: '47 × 32 CM',
    sizeVertical: '32 × 47 CM',
    diagram: '/zPrint/projects/posters/diagram.svg',
    animation: '/zPrint/projects/posters/animation.svg',
    icon: 'posters',
  },];



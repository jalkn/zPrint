export interface JakoProject {
  slug: string;
  label: string;
  title: string;
  specs: string;
  concept: string;
  diagram: string;
  animation: string;
  audioFreqs: number[];
  icon: 'helio' | 'pipeline' | 'puls';
}

export const PROJECTS: JakoProject[] = [
  {
    slug: 'helio-convergence',
    label: 'SUNWATCH',
    title: 'SUNWATCH',
    specs: 'AZIMUTH / ELEVATION · SOLAR GEOMETRY · REAL-TIME',
    concept: 'Maps live solar azimuth and elevation into a breathing two-triangle horizon.',
    diagram: '/projects/helio-convergence/diagram.svg',
    animation: '/projects/helio-convergence/animation.svg',
    audioFreqs: [196, 293.66, 392],
    icon: 'helio',
  },
  {
    slug: 'pipeline-to-motion',
    label: 'PIPELINE',
    title: 'PIPELINE',
    specs: 'B-SPLINE GRAPH · SVG/SMIL · DATA FLOW',
    concept: 'Transforms a graph into a live data flow along cubic B-splines.',
    diagram: '/projects/pipeline-to-motion/diagram.svg',
    animation: '/projects/pipeline-to-motion/animation.svg',
    audioFreqs: [220, 329.63, 440],
    icon: 'pipeline',
  },
  {
    slug: 'puls-sequencer',
    label: 'P.U.L.S.',
    title: 'P.U.L.S.',
    specs: 'RADIAL SEQUENCER · SVG/SMIL · WAVE MAPPING',
    concept: 'Experimental wave-drop radial mapping.',
    diagram: '/projects/puls-sequencer/diagram.svg',
    animation: '/projects/puls-sequencer/animation.svg',
    audioFreqs: [174.61, 261.63, 349.23],
    icon: 'puls',
  },
];

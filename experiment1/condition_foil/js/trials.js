import { scenarios } from '../../scenarios.js';

// Define common options for each scenario type
const s1_options = [
    "Why did Sally instead of Frank open the window?",
    "Why did Sally open the window instead of not opening it?",
    "Why did Sally open the window instead of turning on the air conditioning?"
];

const s2_options = [
    "Why did Justin put on his rain jacket instead of offering rain protection to Frank?",
    "Why did Justin put on his rain jacket instead of not using it?", 
    "Why did Justin put on his rain jacket instead of his rain poncho?"
];

const s3_options = [
    "Why did Percy screw the screw into the tabletop instead of into the table leg?",
    "Why did Percy screw the screw instead of hammering a nail into the tabletop?",
    "Why did Percy instead of Mohammed screw the screw into the tabletop?"
];

const s4_options = [
    "Why did Robert go surfing on Saturday instead of Sunday?",
    "Why did Robert go surfing instead of going on a hike on Saturday?",
    "Why did Robert go surfing instead of not go surfing on Saturday?"
];

const s5_options = [
    "Why did Tina instead of Tom walk their dog at night?",
    "Why did Tina walk their dog at night instead of not walking it?",
    "Why did Tina walk their dog at night instead of walking it during the day?"
];

// Define the trials for the foil condition
var foil_trials = [
    // S1 trials
    {
        trial: "s1_c1",
        question: "Why did Sally open the window?",
        scenario: scenarios.s1,
        options: s1_options
    },
    {
        trial: "s1_c2",
        question: "Why did Sally open the window?",
        scenario: scenarios.s2,
        options: s1_options
    },
    {
        trial: "s1_c3",
        question: "Why did Sally open the window?",
        scenario: scenarios.s3,
        options: s1_options
    },
    // S2 trials
    {
        trial: "s2_c1",
        question: "Why did Justin put on his rain jacket?",
        scenario: scenarios.s4,
        options: s2_options
    },
    {
        trial: "s2_c2",
        question: "Why did Justin put on his rain jacket?",
        scenario: scenarios.s5,
        options: s2_options
    },
    {
        trial: "s2_c3",
        question: "Why did Justin put on his rain jacket?",
        scenario: scenarios.s6,
        options: s2_options
    },
    // S3 trials
    {
        trial: "s3_c1",
        question: "Why did Percy screw the screw into the tabletop?",
        scenario: scenarios.s7,
        options: s3_options
    },
    {
        trial: "s3_c2",
        question: "Why did Percy screw the screw into the tabletop?",
        scenario: scenarios.s8,
        options: s3_options
    },
    {
        trial: "s3_c3",
        question: "Why did Percy screw the screw into the tabletop?",
        scenario: scenarios.s9,
        options: s3_options
    },
    // S4 trials
    {
        trial: "s4_c1",
        question: "Why did Robert go surfing on Saturday?",
        scenario: scenarios.s10,
        options: s4_options
    },
    {
        trial: "s4_c2",
        question: "Why did Robert go surfing on Saturday?",
        scenario: scenarios.s11,
        options: s4_options
    },
    {
        trial: "s4_c3",
        question: "Why did Robert go surfing on Saturday?",
        scenario: scenarios.s12,
        options: s4_options
    },
    // S5 trials
    {
        trial: "s5_c1",
        question: "Why did Tina walk their dog at night?",
        scenario: scenarios.s13,
        options: s5_options
    },
    {
        trial: "s5_c2",
        question: "Why did Tina walk their dog at night?",
        scenario: scenarios.s14,
        options: s5_options
    },
    {
        trial: "s5_c3",
        question: "Why did Tina walk their dog at night?",
        scenario: scenarios.s15,
        options: s5_options
    }
];

export { foil_trials };

import { scenarios } from '../../scenarios.js';

// Define common options for each scenario type
const s1_exp_hindsight_options = [
    "Frank opens the window.",
    "Sally does not open the window.",
    "Sally turns on the air conditioning."
];

const s2_exp_hindsight_options = [
    "Justin offers rain protection to Frank.",
    "Justin does not put on his rain jacket.",
    "Justin puts on his rain poncho."
];

const s3_exp_hindsight_options = [
    "Percy screws the screw into the table leg.",
    "Percy hammers a nail into the tabletop.",
    "Mohammed screws the screw into the tabletop."
];

const s4_exp_hindsight_options = [
    "Robert went surfing on Sunday.",
    "Robert went on a hike on Saturday.",
    "Robert did not go surfing on Saturday."
];

const s5_exp_hindsight_options = [
    "Tom walks their dog at night.",
    "Tina does not walk their dog.",
    "Tina walks their dog during the day."
];


// Define the trials for the hindsight expectation condition
var exp_hindsight_trials = [
    // S1 trials
    {
        trial: "s1_c1",
        event: "Sally opens the window.",
        scenario: scenarios.s1,
        options: s1_exp_hindsight_options
    },
    {
        trial: "s1_c2",
        event: "Sally opens the window.",
        scenario: scenarios.s2,
        options: s1_exp_hindsight_options
    },
    {
        trial: "s1_c3",
        event: "Sally opens the window.",
        scenario: scenarios.s3,
        options: s1_exp_hindsight_options
    },
    // S2 trials
    {
        trial: "s2_c1",
        event: "Justin puts on his rain jacket.",
        scenario: scenarios.s4,
        options: s2_exp_hindsight_options
    },
    {
        trial: "s2_c2",
        event: "Justin puts on his rain jacket.",
        scenario: scenarios.s5,
        options: s2_exp_hindsight_options
    },
    {
        trial: "s2_c3",
        event: "Justin puts on his rain jacket.",
        scenario: scenarios.s6,
        options: s2_exp_hindsight_options
    },
    // S3 trials
    {
        trial: "s3_c1",
        event: "Percy screws the screw into the tabletop.",
        scenario: scenarios.s7,
        options: s3_exp_hindsight_options
    },
    {
        trial: "s3_c2",
        event: "Percy screws the screw into the tabletop.",
        scenario: scenarios.s8,
        options: s3_exp_hindsight_options
    },
    {
        trial: "s3_c3",
        event: "Percy screws the screw into the tabletop.",
        scenario: scenarios.s9,
        options: s3_exp_hindsight_options
    },
    // S4 trials
    {
        trial: "s4_c1",
        event: "Robert went surfing on Saturday.",
        scenario: scenarios.s10,
        options: s4_exp_hindsight_options
    },
    {
        trial: "s4_c2",
        event: "Robert went surfing on Saturday.",
        scenario: scenarios.s11,
        options: s4_exp_hindsight_options
    },
    {
        trial: "s4_c3",
        event: "Robert went surfing on Saturday.",
        scenario: scenarios.s12,
        options: s4_exp_hindsight_options
    },
    // S5 trials
    {
        trial: "s5_c1",
        event: "Tina walks their dog at night.",
        scenario: scenarios.s13,
        options: s5_exp_hindsight_options
    },
    {
        trial: "s5_c2",
        event: "Tina walks their dog at night.",
        scenario: scenarios.s14,
        options: s5_exp_hindsight_options
    },
    {
        trial: "s5_c3",
        event: "Tina walks their dog at night.",
        scenario: scenarios.s15,
        options: s5_exp_hindsight_options
    }
];

export { exp_hindsight_trials };

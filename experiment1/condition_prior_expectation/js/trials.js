import { scenarios } from '../../scenarios.js';

// Define common options for each scenario type

// Helper function to shuffle arrays
function shuffleArray(array) {
    for (let i = array.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [array[i], array[j]] = [array[j], array[i]];
    }
    return array;
}

// Helper function to shuffle bullet points in HTML
function shuffleBulletPoints(htmlString) {
    // Extract the list items
    const liRegex = /<li>(.*?)<\/li>/g;
    const matches = [...htmlString.matchAll(liRegex)];
    const bulletPoints = matches.map(match => match[1]);
    
    // Shuffle the bullet points
    const shuffledPoints = shuffleArray([...bulletPoints]);
    
    // Reconstruct the HTML with shuffled points
    return `<ul><li>${shuffledPoints.join('</li><li>')}</li></ul>`;
}

const s1_exp_options = [
    "Frank opens the window.",
    "Sally does not open the window.",
    "Sally turns on the air conditioning."
];

const s2_exp_options = [
    "Justin offers rain protection to Frank.",
    "Justin does not put on his rain jacket.",
    "Justin puts on his rain poncho."
];

const s3_exp_options = [
    "Percy screws the screw into the table leg.",
    "Percy hammers a nail into the tabletop.",
    "Mohammed screws the screw into the tabletop."
];

const s4_exp_options = [
    "Robert went surfing on Sunday.",
    "Robert went on a hike on Saturday.",
    "Robert did not go surfing on Saturday."
];

const s5_exp_options = [
    "Tom walks their dog at night.",
    "Tina does not walk their dog.",
    "Tina walks their dog during the day."
];

// Define the trials for the expectation condition
var expectation_trials = [
    // S1 trials
    {
        trial: "s1_c1_exp",
        scenario: scenarios.s1,
        options: s1_exp_options
    },
    {
        trial: "s1_c2_exp",
        scenario: scenarios.s2,
        options: s1_exp_options
    },
    {
        trial: "s1_c3_exp",
        scenario: scenarios.s3,
        options: s1_exp_options
    },
    // S2 trials
    {
        trial: "s2_c1_exp",
        scenario: scenarios.s4,
        options: s2_exp_options
    },
    {
        trial: "s2_c2_exp",
        scenario: scenarios.s5,
        options: s2_exp_options
    },
    {
        trial: "s2_c3_exp",
        scenario: scenarios.s6,
        options: s2_exp_options
    },
    // S3 trials
    {
        trial: "s3_c1_exp",
        scenario: scenarios.s7,
        options: s3_exp_options
    },
    {
        trial: "s3_c2_exp",
        scenario: scenarios.s8,
        options: s3_exp_options
    },
    {
        trial: "s3_c3_exp",
        scenario: scenarios.s9,
        options: s3_exp_options
    },
    // S4 trials
    {
        trial: "s4_c1_exp",
        scenario: scenarios.s10,
        options: s4_exp_options
    },
    {
        trial: "s4_c2_exp",
        scenario: scenarios.s11,
        options: s4_exp_options
    },
    {
        trial: "s4_c3_exp",
        scenario: scenarios.s12,
        options: s4_exp_options
    },
    // S5 trials
    {
        trial: "s5_c1_exp",
        scenario: scenarios.s13,
        options: s5_exp_options
    },
    {
        trial: "s5_c2_exp",
        scenario: scenarios.s14,
        options: s5_exp_options
    },
    {
        trial: "s5_c3_exp",
        scenario: scenarios.s15,
        options: s5_exp_options
    }
];

// Add the on_load function to all trials
expectation_trials = expectation_trials.map(trial => ({
    ...trial,
    on_load: function() {
        this.scenario = shuffleBulletPoints(this.scenario);
        this.options = shuffleArray([...this.options]);
    }
}));

export { expectation_trials };
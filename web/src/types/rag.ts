export interface Source {
    section: string;
    page   : number;
    part   : number;
    score  : number;
}

export interface AskResponse {
    answer : string;
    sources: Source[];
}
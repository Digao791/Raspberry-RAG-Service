export interface Source {
    section: string;
    page   : number;
    part   : number;
    score  : number;
}

export interface AskResponse {
    found  : boolean;
    answer : string;
    sources: Source[];
}
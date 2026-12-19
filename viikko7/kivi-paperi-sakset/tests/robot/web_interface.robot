*** Settings ***
Library     WebGameLibrary.py
Suite Setup       Start Test Web Server
Suite Teardown    Stop Test Web Server


*** Test Cases ***
Player Can Select A Game
    Open The Game
    Page Should Contain    Valitse pelityyppi
    Choose Game    Pelaaja vs. pelaaja
    Page Should Contain    Pelaaja vs. pelaaja

Move Buttons Show Names And Icons
    Choose Game    Pelaaja vs. pelaaja
    Move Buttons Should Include Icons

Player Versus Player Can Finish A Round
    Choose Game    Pelaaja vs. pelaaja
    Play Move    Kivi
    Page Should Contain    Pelaaja 2: tee siirtosi.
    Play Move    Sakset
    Page Should Contain    Ensimmäinen pelaaja voitti!
    Player One Score Should Be    1
    Player Two Score Should Be    0
    Draw Count Should Be    0

Player Can Play Against The Basic AI
    Choose Game    Pelaaja vs. tekoäly
    Play Move    Kivi
    Page Should Contain    Pelaaja 2 / tietokone

Player Can Play Against The Improved AI
    Choose Game    Pelaaja vs. parannettu tekoäly
    Play Move    Paperi
    Page Should Contain    parannettu tekoäly

Player Wins The Match With Three Points And A Two Point Lead
    Choose Game    Pelaaja vs. pelaaja
    Play Move    Kivi
    Play Move    Sakset
    Play Move    Kivi
    Play Move    Paperi
    Play Move    Kivi
    Play Move    Sakset
    Play Move    Kivi
    Play Move    Paperi
    Play Move    Kivi
    Play Move    Sakset
    Page Should Contain    Ensimmäinen pelaaja voitti!
    Player One Score Should Be    3
    Player Two Score Should Be    2
    Page Should Contain    name="siirto"
    Play Move    Kivi
    Play Move    Sakset
    Page Should Contain    Peli päättyi: ensimmäinen pelaaja voitti!
    Player One Score Should Be    4
    Player Two Score Should Be    2
    Page Should Not Contain    name="siirto"

Player Can Start Over
    Choose Game    Pelaaja vs. tekoäly
    Play Move    Sakset
    Start Over
    Page Should Contain    Valitse pelityyppi

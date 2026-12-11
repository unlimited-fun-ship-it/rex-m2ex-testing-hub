# RR scripting gap report

Branch: `/mnt/data/08_Projects/rex-m2ex-offshoot-stuff/wt-scripting-latest`  
Commit: `784fe39afdb7`  
Engine: rtw  
Docs: `/mnt/data/08_Projects/rex-m2ex-offshoot-stuff/feral-docs/repo/documentation/feature_guides/scripts`

## Summary

| Surface | Documented | Found in source | Missing |
|---|---:|---:|---:|
| Commands | 265 | 296 | 0 |
| Conditions | 325 | 334 | 15 |
| Events | 249 | 212 | 53 |
| Console commands | 83 | 192 | 21 |

## Commands

- Documented: 265
- Found in source: 296
- Missing: 0
- Source-only: 31

**47 parser-compatible no-op compatibility stubs are included in source; they parse but do not implement the underlying UI behaviour yet.**

### Missing

| Identifier | New | Section | Doc link |
|---|---|---|---|

<details><summary>Source-only identifiers</summary>

- `abs_counter` — src/game_rtw/script_semantics.cpp:2732
- `add_counter` — src/game_rtw/script_semantics.cpp:2383
- `add_random_money` — src/game_rtw/script_campaign.cpp:1610
- `change_battle_model` — src/game_rtw/script_campaign.cpp:1899
- `clamp_counter` — src/game_rtw/script_semantics.cpp:2679
- `close_scroll` — src/game_rtw/script_semantics.cpp:1394
- `cull_faction` — src/game_rtw/script_campaign.cpp:477
- `deselect_unit` — src/game_rtw/script_battle.cpp:3616
- `game_quit` — src/game_rtw/script_battle.cpp:3429
- `get_counter` — src/game_rtw/script_semantics.cpp:2779
- `give_settlement` — src/game_rtw/script_campaign.cpp:325
- `historic_event` — src/game_rtw/script_campaign.cpp:1670
- `I_AdvisorSpeechPlaying` — src/game_rtw/ui/ui_advisor.cpp:61
- `I_CompareCounter` — src/game_rtw/script_semantics.cpp:3053
- `I_SoundPlaying` — src/game_rtw/script_sound.cpp:275
- `I_TimerElapsed` — src/game_rtw/script_semantics.cpp:3649
- `inc_event_counter` — src/game_rtw/script_campaign.cpp:1851
- `rename_faction` — src/game_rtw/script_campaign.cpp:218
- `rename_region` — src/game_rtw/script_campaign.cpp:722
- `rename_settlement` — src/game_rtw/script_campaign.cpp:595
- `reveal_area` — src/game_rtw/script_ui.cpp:734
- `reveal_radius` — src/game_rtw/script_ui.cpp:809
- `reveal_region` — src/game_rtw/script_ui.cpp:670
- `select_unit` — src/game_rtw/script_battle.cpp:3572
- `set` — src/game_rtw/script_semantics.cpp:2569
- `set_ai_personality` — src/game_rtw/script_campaign.cpp:277
- `set_event_counter` — src/game_rtw/script_campaign.cpp:1797
- `spawn_army` — src/game_rtw/script_campaign.cpp:1232
- `wait_monitors` — src/game_rtw/script_semantics.cpp:2228
- `while_fast` — src/game_rtw/script_semantics.cpp:1923
- `while_yield` — src/game_rtw/script_semantics.cpp:1885

</details>


## Conditions

- Documented: 325
- Found in source: 334
- Missing: 15
- Source-only: 24

### Missing

| Identifier | New | Section | Doc link |
|---|---|---|---|
| `ConstructionItemClicked` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2169) |
| `FeralUIType` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2916) |
| `HomeSettlementBuildingExists` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2340) |
| `I_AnnotationDisplayed` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2907) |
| `I_IsTutorialEnabled` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2151) |
| `I_UnitCardSelected` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2232) |
| `MerchantIsAvailableToBuild` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2925) |
| `RecruitmentItemClicked` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2178) |
| `RegionMerchantCount` |  |  | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L1674) |
| `RegionTradingResource` |  |  | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L1629) |
| `ScrollDidOpen` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2196) |
| `Toggled` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L2106) |
| `TradingExotic` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L1638) |
| `TradingGroup` |  |  | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L1665) |
| `TradingResource` |  |  | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_conditions.txt#L1620) |

<details><summary>Source-only identifiers</summary>

- `AncillaryObtained` — src/game_rtw/character_state_inspection.cpp:1787
- `BattleSettlementGateDefence` — src/game_rtw/battle_state_inspection.cpp:2143
- `BodyguardUnit` — src/game_rtw/character_state_inspection.cpp:1012
- `BuildingName` — src/game_rtw/settlement_state_inspection.cpp:1199
- `CharacterAge` — src/game_rtw/character_state_inspection.cpp:120
- `CityPopulation` — src/game_rtw/settlement_state_inspection.cpp:1311
- `EventCounter` — src/game_rtw/game_state_inspection.cpp:618
- `EventCounterType` — src/game_rtw/game_state_inspection.cpp:524
- `FactionExportsResource` — src/game_rtw/settlement_state_inspection.cpp:2119
- `FactionImportsResource` — src/game_rtw/settlement_state_inspection.cpp:2088
- `FactionOwnsResource` — src/game_rtw/settlement_state_inspection.cpp:2059
- `FatherAncillary` — src/game_rtw/character_state_inspection.cpp:1743
- `HasHiddenResource` — src/game_rtw/settlement_state_inspection.cpp:1953
- `HasTradeAgreementWith` — src/game_rtw/faction_state_inspection.cpp:731
- `HighestAttSharedChar` — src/game_rtw/character_state_inspection.cpp:411
- `HighestTraitSharedChar` — src/game_rtw/character_state_inspection.cpp:494
- `I_EventCounter` — src/game_rtw/game_state_inspection.cpp:660
- `I_NumBuildingsFaction` — src/game_rtw/settlement_state_inspection.cpp:2270
- `I_NumCharacterFaction` — src/game_rtw/character_state_inspection.cpp:1923
- `IsAtWar` — src/game_rtw/faction_state_inspection.cpp:1804
- `IsSeason` — src/game_rtw/game_state_inspection.cpp:366
- `SenateOffice` — src/game_rtw/game_state_inspection.cpp:581
- `SettlementFoodTurnsRemaining` — src/game_rtw/settlement_state_inspection.cpp:1602
- `SettlementUnderSiege` — src/game_rtw/settlement_state_inspection.cpp:1707

</details>


## Events

- Documented: 249
- Found in source: 212
- Missing: 53
- Source-only: 16

### Missing

| Identifier | New | Section | Doc link |
|---|---|---|---|
| `AdvisorAudioStopped` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L604) |
| `AdvisorOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1189) |
| `AgentHubOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1089) |
| `AgentListPopulated` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L539) |
| `AmbushMode` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1229) |
| `BattleMapGesture` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1074) |
| `BattleMinimapAction` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L189) |
| `BattleNewsTabOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1244) |
| `BattlePlayerUnitSelected` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L194) |
| `BattleReinforcementsHack` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L204) |
| `BattleToggleMenu` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1224) |
| `BattleUnitActionStatus` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L584) |
| `CampaignDoingBadly` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1069) |
| `CampaignMapGesture` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1064) |
| `ContextPopupInteraction` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L949) |
| `DiplomacyConstructingCounterOffer` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L959) |
| `DiplomacyConstructingOffer` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L954) |
| `DiplomacyOpponentPresentsCounterOffer` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L969) |
| `DiplomacyOpponentPresentsOffer` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L964) |
| `ElectionResults` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1219) |
| `EmbargoIsAvailable` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1254) |
| `EnemySettlementSelected` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1149) |
| `EnteredCityView` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L184) |
| `EnterTacticalMode` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L199) |
| `FactionSenatePolicy` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L984) |
| `FailedToEndTurn` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1269) |
| `FeralNewsVisible` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1084) |
| `FormationTypesShown` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1194) |
| `FriendlySettlementSelected` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1144) |
| `HideBattleUI` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1079) |
| `HighTaxesCauseDisorder` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1264) |
| `ItemDeselected` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L594) |
| `MapOverlayOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1154) |
| `MergeArmiesOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1209) |
| `MissionSelected` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L564) |
| `MoveRetinueAncillaryDeselected` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L559) |
| `MoveRetinueAncillarySelected` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L554) |
| `MoveRetinueOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1094) |
| `MoveRetinuePopulated` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L544) |
| `MoveRetinuePressed` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L549) |
| `NewsTabClosed` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1234) |
| `NewsTabOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1239) |
| `OwnFactionDetailsOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1099) |
| `QuickListsOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1249) |
| `RoutesBlockaded` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1214) |
| `SelectionAssistPossible` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L929) |
| `SendAgentPanel` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1119) |
| `SettlementButtonPressed` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L934) |
| `SettlementCharacter` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1029) |
| `SiegeDetailsShown` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1159) |
| `TacticalMapShown` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1169) |
| `UnitInfoOpened` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L599) |
| `UnitsGrouped` | yes | New 2.0.0 -> 2.0.3 Events | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_events.txt#L1179) |

<details><summary>Source-only identifiers</summary>

- `AcquiredAncillary` — src/game_rtw/character_triggers.cpp:136
- `BecomeAedile` — src/game_rtw/campaign_triggers.cpp:346
- `BecomeCensor` — src/game_rtw/campaign_triggers.cpp:385
- `BecomeConsul` — src/game_rtw/campaign_triggers.cpp:372
- `BecomePontifexMaximus` — src/game_rtw/campaign_triggers.cpp:398
- `BecomePraetor` — src/game_rtw/campaign_triggers.cpp:359
- `BecomeQuaestor` — src/game_rtw/campaign_triggers.cpp:286
- `BecomeSenateOfficer` — src/game_rtw/campaign_triggers.cpp:514
- `CeasedAedile` — src/game_rtw/campaign_triggers.cpp:449
- `CeasedCensor` — src/game_rtw/campaign_triggers.cpp:488
- `CeasedConsul` — src/game_rtw/campaign_triggers.cpp:475
- `CeasedPontifexMaximus` — src/game_rtw/campaign_triggers.cpp:501
- `CeasedPraetor` — src/game_rtw/campaign_triggers.cpp:462
- `CeasedQuaestor` — src/game_rtw/campaign_triggers.cpp:436
- `CeasedSenateOfficer` — src/game_rtw/campaign_triggers.cpp:527
- `EventCounter` — src/game_rtw/campaign_triggers.cpp:685

</details>


## RomeShell / dev-console commands

- Documented: 83
- Found: 192
- Missing: 21

| Command | Doc link |
|---|---|
| `add_expenditure` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L11) |
| `add_income` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L16) |
| `all_ai` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L36) |
| `become_protector` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L46) |
| `check_persistent_var` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L71) |
| `crash` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L81) |
| `create_merchant` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L101) |
| `dump_diplo_stats` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L141) |
| `dump_proposition_stats` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L146) |
| `gesture_para` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L166) |
| `give_everything` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L176) |
| `imgui_set` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L216) |
| `paths_per_tick` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L281) |
| `reload_ui` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L301) |
| `reseed_random` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L306) |
| `set_fow` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L326) |
| `set_move_points` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L341) |
| `showmethemoney` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L356) |
| `swap_unit` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L366) |
| `toggle_automanage` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L381) |
| `toggle_path_draw` | [doc](https://github.com/FeralInteractive/romeremastered/blob/main/documentation/feature_guides/scripts/docudemon_romeshell.txt#L391) |

## EDB conditions found in source

- `agent_in_city` — src/game_rtw/building_db.cpp:2377
- `ai_controlled` — src/game_rtw/building_db.cpp:2376
- `building_factions` — src/game_rtw/building_db.cpp:2369
- `building_is_own_culture` — src/game_rtw/building_db.cpp:2396
- `building_present` — src/game_rtw/building_db.cpp:2364
- `building_present_min_level` — src/game_rtw/building_db.cpp:2365
- `building_present_specific_level` — src/game_rtw/building_db.cpp:2366
- `capability` — src/game_rtw/building_db.cpp:2370
- `control_city` — src/game_rtw/building_db.cpp:2385
- `diplomatic_status` — src/game_rtw/building_db.cpp:2380
- `event_counter` — src/game_rtw/building_db.cpp:2374
- `faction_leader_attribute` — src/game_rtw/building_db.cpp:2379
- `faction_leader_trait` — src/game_rtw/building_db.cpp:2378
- `factions` — src/game_rtw/building_db.cpp:2368
- `garrisoned_unit` — src/game_rtw/building_db.cpp:2389
- `governor_ancillary` — src/game_rtw/building_db.cpp:2393
- `governor_attribute` — src/game_rtw/building_db.cpp:2392
- `governor_in_residence` — src/game_rtw/building_db.cpp:2375
- `governor_trait` — src/game_rtw/building_db.cpp:2391
- `hidden_resource` — src/game_rtw/building_db.cpp:2372
- `is_capital` — src/game_rtw/building_db.cpp:2394
- `marian_reforms` — src/game_rtw/building_db.cpp:2373
- `no_building_tagged` — src/game_rtw/building_db.cpp:2390
- `num_building_exist` — src/game_rtw/building_db.cpp:2386
- `population` — src/game_rtw/building_db.cpp:2395
- `population_squalor` — src/game_rtw/building_db.cpp:2383
- `port` — src/game_rtw/building_db.cpp:2367
- `random_percent` — src/game_rtw/building_db.cpp:2387
- `resource` — src/game_rtw/building_db.cpp:2371
- `settlement_has_plague` — src/game_rtw/building_db.cpp:2384
- `settlement_order_level` — src/game_rtw/building_db.cpp:2382
- `settlement_tax_level` — src/game_rtw/building_db.cpp:2381
- `treasury` — src/game_rtw/building_db.cpp:2388

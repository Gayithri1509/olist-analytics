```mermaid

erDiagram

&#x20; customers ||--o{ orders : places

&#x20; orders ||--o{ order\_items : contains

&#x20; orders ||--o{ order\_payments : paid\_by

&#x20; orders ||--o| order\_reviews\_clean : reviewed\_by

&#x20; products ||--o{ order\_items : sold\_as

&#x20; sellers ||--o{ order\_items : sells

&#x20; product\_category\_name\_translation ||--o{ products : translates

&#x20; geolocation\_clean }o--o{ customers : zip\_prefix

&#x20; geolocation\_clean }o--o{ sellers : zip\_prefix

```


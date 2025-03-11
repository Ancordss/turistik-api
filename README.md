# to build tables

firts uncompres the wallet inside the proyect
create .env with the value


```
DATABASE_URL=oracle+oracledb://USER:PASSWORD@turistik_high
```

now run

````
poetry run task migrate
poetry run task create-migration

```


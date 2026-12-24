od idlelib importuj rpc

definiuj remote_object_tree_item(item):
    wrapper = WrappedObjectTreeItem(item)
    oid = identyfikator(wrapper)
    rpc.objecttable[oid] = wrapper
    zwróć oid

klasa WrappedObjectTreeItem:
    # Lives in PYTHON subprocess

    definiuj __init__(self, item):
        self.__item = item

    definiuj __getattr__(self, name):
        value = pobierz_atrybut(self.__item, name)
        zwróć value

    definiuj _GetSubList(self):
        sub_list = self.__item._GetSubList()
        zwróć lista(przekształć(remote_object_tree_item, sub_list))

klasa StubObjectTreeItem:
    # Lives in IDLE process

    definiuj __init__(self, sockio, oid):
        self.sockio = sockio
        self.oid = oid

    definiuj __getattr__(self, name):
        value = rpc.MethodProxy(self.sockio, self.oid, name)
        zwróć value

    definiuj _GetSubList(self):
        sub_list = self.sockio.remotecall(self.oid, "_GetSubList", (), {})
        zwróć [StubObjectTreeItem(self.sockio, oid) dla oid wewnątrz sub_list]


jeśli __name__ == '__main__':
    od unittest importuj main
    main('idlelib.idle_test.test_debugobj_r', verbosity=2)
